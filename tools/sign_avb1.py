#!/usr/bin/env python3
"""Sign or verify Android boot/recovery images with AVB 1.0 BootSignature (DER ASN.1)."""

import argparse
import datetime
import hashlib
import os
import struct
import sys

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.x509.oid import NameOID

BOOT_MAGIC = b"ANDROID!"
# SEQUENCE { OID 1.2.840.113549.1.1.11 (sha256WithRSAEncryption) } (no NULL, matching AOSP BootSignature)
ALG_ID_SHA256_RSA = bytes.fromhex("300b06092a864886f70d01010b")


def align_up(val, align):
    return (val + align - 1) // align * align


def boot_payload_end(data):
    """Return payload_end and page_size for an Android boot image header v0..v2."""
    if len(data) < 1632 or data[:8] != BOOT_MAGIC:
        raise ValueError("not an Android boot image (missing ANDROID! magic)")
    (
        kernel_size,
        _kernel_addr,
        ramdisk_size,
        _ramdisk_addr,
        second_size,
        _second_addr,
        _tags_addr,
        page_size,
        header_version,
        _os_version,
    ) = struct.unpack_from("<10I", data, 8)
    if page_size < 2048 or (page_size & (page_size - 1)) != 0:
        raise ValueError(f"invalid page_size: {page_size}")
    end = (
        page_size
        + align_up(kernel_size, page_size)
        + align_up(ramdisk_size, page_size)
        + align_up(second_size, page_size)
    )
    if header_version >= 1:
        dtbo_size, _dtbo_off = struct.unpack_from("<IQ", data, 1632)
        end += align_up(dtbo_size, page_size)
    if header_version >= 2:
        dtb_size, _dtb_addr = struct.unpack_from("<IQ", data, 1648)
        end += align_up(dtb_size, page_size)
    if len(data) < end:
        raise ValueError(f"image truncated: len={len(data)} < payload_end={end}")
    return end, page_size


def der_len(n):
    if n < 0x80:
        return bytes([n])
    b = n.to_bytes((n.bit_length() + 7) // 8, "big")
    return bytes([0x80 | len(b)]) + b


def der_tlv(tag, val):
    return bytes([tag]) + der_len(len(val)) + val


def der_int(v):
    if v < 0:
        raise ValueError("negative integer unsupported")
    if v == 0:
        b = b"\x00"
    else:
        b = v.to_bytes((v.bit_length() + 7) // 8, "big")
        if b[0] & 0x80:
            b = b"\x00" + b
    return der_tlv(0x02, b)


def der_printable_string(s):
    return der_tlv(0x13, s.encode("ascii"))


def der_seq(items):
    return der_tlv(0x30, b"".join(items))


def der_octet(b):
    return der_tlv(0x04, b)


def parse_tlv(buf, off=0):
    if off >= len(buf):
        raise ValueError(f"unexpected end of DER buffer at {off:#x}")
    start = off
    tag = buf[off]
    off += 1
    if off >= len(buf):
        raise ValueError("truncated DER length")
    ln = buf[off]
    off += 1
    if ln & 0x80:
        n = ln & 0x7F
        if n == 0 or off + n > len(buf):
            raise ValueError("invalid DER indefinite/truncated length")
        ln = int.from_bytes(buf[off : off + n], "big")
        off += n
    if off + ln > len(buf):
        raise ValueError(f"DER value at {start:#x} runs past buffer")
    return tag, buf[off : off + ln], buf[start : off + ln], off + ln


def load_or_create_key_cert(key_path):
    """Load RSA-2048 private key + self-signed X.509v3 cert from PEM, or generate and save."""
    if key_path and os.path.exists(key_path):
        pem_data = open(key_path, "rb").read()
        key = serialization.load_pem_private_key(pem_data, password=None)
        cert = x509.load_pem_x509_certificate(pem_data)
        return key, cert

    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    subject = issuer = x509.Name(
        [
            x509.NameAttribute(NameOID.COUNTRY_NAME, "US"),
            x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, "California"),
            x509.NameAttribute(NameOID.LOCALITY_NAME, "Mountain View"),
            x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Android"),
            x509.NameAttribute(NameOID.ORGANIZATIONAL_UNIT_NAME, "Android"),
            x509.NameAttribute(NameOID.COMMON_NAME, "Android"),
            x509.NameAttribute(NameOID.EMAIL_ADDRESS, "android@android.com"),
        ]
    )
    now = datetime.datetime(2008, 2, 29, 1, 33, 46, tzinfo=datetime.timezone.utc)
    serial = x509.random_serial_number()
    ski = x509.SubjectKeyIdentifier.from_public_key(key.public_key())
    aki = x509.AuthorityKeyIdentifier(
        key_identifier=ski.digest,
        authority_cert_issuer=[x509.DirectoryName(issuer)],
        authority_cert_serial_number=serial,
    )
    tmp_cert = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(issuer)
        .public_key(key.public_key())
        .serial_number(serial)
        .not_valid_before(now)
        .not_valid_after(datetime.datetime(2035, 7, 17, 1, 33, 46, tzinfo=datetime.timezone.utc))
        .add_extension(ski, critical=False)
        .add_extension(aki, critical=False)
        .add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=False)
        .sign(key, hashes.SHA256())
    )
    # Newer python-cryptography refuses hashes.SHA1() in CertificateBuilder.sign(),
    # while AOSP verity.x509.pem (used by stock boot.img and TWRP) is sha1WithRSAEncryption.
    # Re-sign the TBS certificate with SHA-1 RSA PKCS#1 v1.5 for 1:1 parity.
    _, tmp_body, _, _ = parse_tlv(tmp_cert.public_bytes(serialization.Encoding.DER), 0)
    _, _, tbs_raw, _ = parse_tlv(tmp_body, 0)
    alg_sha256_null = bytes.fromhex("300d06092a864886f70d01010b0500")
    alg_sha1_null = bytes.fromhex("300d06092a864886f70d0101050500")
    if tbs_raw.count(alg_sha256_null) != 1:
        raise ValueError("unexpected TBS signature algorithm layout")
    tbs_sha1 = tbs_raw.replace(alg_sha256_null, alg_sha1_null, 1)
    cert_sig = key.sign(tbs_sha1, padding.PKCS1v15(), hashes.SHA1())
    cert_der = der_seq([tbs_sha1, alg_sha1_null, der_tlv(0x03, b"\x00" + cert_sig)])
    cert = x509.load_der_x509_certificate(cert_der)
    key.public_key().verify(
        cert.signature, cert.tbs_certificate_bytes, padding.PKCS1v15(), hashes.SHA1()
    )
    if key_path:
        os.makedirs(os.path.dirname(os.path.abspath(key_path)), exist_ok=True)
        pem_bytes = key.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption(),
        ) + cert.public_bytes(serialization.Encoding.PEM)
        with open(key_path, "wb") as f:
            f.write(pem_bytes)
    return key, cert


def verify_image(path):
    """Verify AVB 1.0 BootSignature appended at payload_end of path."""
    data = open(path, "rb").read()
    payload_end, _page_size = boot_payload_end(data)
    tag, body, _raw, sig_end = parse_tlv(data, payload_end)
    if tag != 0x30:
        raise ValueError(f"expected outer SEQUENCE 0x30 at {payload_end:#x}, got {tag:#x}")

    pos = 0
    fields = []
    while pos < len(body):
        fields.append(parse_tlv(body, pos))
        pos = fields[-1][3]
    if len(fields) != 5:
        raise ValueError(f"expected 5 BootSignature fields, got {len(fields)}")

    ver_tag, ver_val, _, _ = fields[0]
    if ver_tag != 0x02 or int.from_bytes(ver_val, "big") != 1:
        raise ValueError(f"unsupported BootSignature formatVersion: {ver_val.hex()}")

    cert_tag, _cert_val, cert_raw, _ = fields[1]
    if cert_tag != 0x30:
        raise ValueError("certificate field is not SEQUENCE")
    cert = x509.load_der_x509_certificate(cert_raw)

    alg_tag, _alg_val, alg_raw, _ = fields[2]
    if alg_tag != 0x30 or alg_raw != ALG_ID_SHA256_RSA:
        raise ValueError(f"unexpected algorithmIdentifier DER: {alg_raw.hex()}")

    attr_tag, attr_val, attr_raw, _ = fields[3]
    if attr_tag != 0x30:
        raise ValueError("authenticatedAttributes is not SEQUENCE")
    t_tag, t_val, _, p2 = parse_tlv(attr_val, 0)
    l_tag, l_val, _, p2 = parse_tlv(attr_val, p2)
    if t_tag != 0x13 or l_tag != 0x02 or p2 != len(attr_val):
        raise ValueError("malformed authenticatedAttributes")
    target = t_val.decode("ascii", "replace")
    signed_len = int.from_bytes(l_val, "big", signed=False)
    if signed_len != payload_end:
        raise ValueError(f"signed length {signed_len} != payload_end {payload_end}")

    sig_tag, sig_bytes, _, _ = fields[4]
    if sig_tag != 0x04:
        raise ValueError("signature field is not OCTET STRING")

    cert.public_key().verify(
        sig_bytes, data[:payload_end] + attr_raw, padding.PKCS1v15(), hashes.SHA256()
    )
    return {
        "payload_end": payload_end,
        "sig_end": sig_end,
        "target": target,
        "key_bits": cert.public_key().key_size,
        "file_size": len(data),
    }


def sign_image(in_path, out_path, target, key_path):
    data = open(in_path, "rb").read()
    payload_end, page_size = boot_payload_end(data)
    body = data[:payload_end]

    key, cert = load_or_create_key_cert(key_path)
    cert_der = cert.public_bytes(serialization.Encoding.DER)
    auth_attrs = der_seq([der_printable_string(target), der_int(payload_end)])
    sig_bytes = key.sign(body + auth_attrs, padding.PKCS1v15(), hashes.SHA256())

    boot_sig = der_seq(
        [
            der_int(1),
            cert_der,
            ALG_ID_SHA256_RSA,
            auth_attrs,
            der_octet(sig_bytes),
        ]
    )
    out_data = body + boot_sig
    padded_len = align_up(len(out_data), page_size)
    out_data += b"\x00" * (padded_len - len(out_data))

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, "wb") as f:
        f.write(out_data)

    info = verify_image(out_path)
    digest = hashlib.sha256(out_data).hexdigest()
    return info, digest


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", "-i", required=True, help="input boot/recovery image")
    ap.add_argument("--output", "-o", help="output signed image")
    ap.add_argument("--target", default="/recovery", help="AVB 1.0 target (default: /recovery)")
    ap.add_argument("--key", help="PEM file holding RSA-2048 private key + X.509 cert")
    ap.add_argument("--verify-only", action="store_true", help="only verify existing BootSignature")
    args = ap.parse_args()

    if args.verify_only:
        info = verify_image(args.input)
        print(
            f"ok   {args.input}: AVB1 BootSignature verified "
            f"(target={info['target']!r}, payload_end={info['payload_end']}, "
            f"key_bits={info['key_bits']}, file_size={info['file_size']})"
        )
        return 0

    if not args.output:
        ap.error("--output is required unless --verify-only is set")

    info, digest = sign_image(args.input, args.output, args.target, args.key)
    print(
        f"ok   {args.output}: {info['file_size']} bytes, sha256 {digest} "
        f"(target={info['target']!r}, payload_end={info['payload_end']}, key_bits={info['key_bits']})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
