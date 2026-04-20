#!/usr/bin/env python3
"""
Generate self-signed certificate for TLS 1.3 testing
Run: python tls/generate_cert.py
"""
import os
import sys
import ipaddress
from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from datetime import datetime, timedelta

def generate_self_signed_cert(
    output_dir=None,
    cert_file="server.crt",
    key_file="server.key",
    common_name="localhost",
    valid_days=365
):
    """Generate self-signed certificate and private key"""
    if output_dir is None:
        # Lấy đường dẫn của file hiện tại
        current_file = os.path.abspath(__file__)
        current_dir = os.path.dirname(current_file)
        output_dir = os.path.join(current_dir, "certs")
    
    # Tạo thư mục nếu chưa tồn tại
    os.makedirs(output_dir, exist_ok=True)
    
    # Generate private key
    print(f"[1/4] Generating RSA 4096-bit private key...")
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=4096,
    )
    
    # Create certificate
    print(f"[2/4] Creating self-signed certificate...")
    subject = issuer = x509.Name([
        x509.NameAttribute(NameOID.COUNTRY_NAME, "VN"),
        x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, "Hanoi"),
        x509.NameAttribute(NameOID.LOCALITY_NAME, "Hanoi"),
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Mid-Project"),
        x509.NameAttribute(NameOID.COMMON_NAME, common_name),
    ])
    
    cert = x509.CertificateBuilder().subject_name(
        subject
    ).issuer_name(
        issuer
    ).public_key(
        private_key.public_key()
    ).serial_number(
        x509.random_serial_number()
    ).not_valid_before(
        datetime.utcnow()
    ).not_valid_after(
        datetime.utcnow() + timedelta(days=valid_days)
    ).add_extension(
        x509.SubjectAlternativeName([
            x509.DNSName("localhost"),
            x509.DNSName("*.localhost"),
            x509.IPAddress(ipaddress.IPv4Address("127.0.0.1")),
            x509.IPAddress(ipaddress.IPv6Address("::1")),
        ]),
        critical=False,
    ).sign(private_key, hashes.SHA256())
    
    # Write private key
    key_path = os.path.join(output_dir, key_file)
    print(f"[3/4] Writing private key to {key_path}")
    with open(key_path, "wb") as f:
        f.write(private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.TraditionalOpenSSL,
            encryption_algorithm=serialization.NoEncryption()
        ))
    
    # Write certificate
    cert_path = os.path.join(output_dir, cert_file)
    print(f"[4/4] Writing certificate to {cert_path}")
    with open(cert_path, "wb") as f:
        f.write(cert.public_bytes(serialization.Encoding.PEM))
    
    print(f"\n✅ Certificate generated successfully!")
    print(f"   Certificate: {cert_path}")
    print(f"   Private Key: {key_path}")
    print(f"   Valid for: {valid_days} days")
    print(f"   Common Name: {common_name}")

if __name__ == "__main__":
    try:
        generate_self_signed_cert()
    except ImportError:
        print("❌ Error: cryptography library not found")
        print("Install with: pip install cryptography")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)
