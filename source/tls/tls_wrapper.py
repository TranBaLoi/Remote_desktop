# tls/tls_wrapper.py
"""
TLS 1.3 wrapper for socket connections
Provides easy-to-use functions for both server and client
"""
import ssl
import socket
import os

CERT_FILE = "C:\\Users\\Loi\\Desktop\\LTM\\BTL\\mid-project-198510558\\source\\tls\\certs\\server.crt"
KEY_FILE = "C:\\Users\\Loi\\Desktop\\LTM\\BTL\\mid-project-198510558\\source\\tls\\certs\\server.key"

def create_server_ssl_context(
    certfile=CERT_FILE,
    keyfile=KEY_FILE,
    min_version=ssl.TLSVersion.TLSv1_3
):
    if not os.path.exists(certfile) or not os.path.exists(keyfile):
        raise FileNotFoundError(
            f"Certificate or key file not found.\n"
            f"Run: python tls/generate_cert.py to generate certificates."
        )
    
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.minimum_version = min_version
    
    # Load certificate and private key
    context.load_cert_chain(certfile=certfile, keyfile=keyfile)
    
    # Security settings
    context.set_ciphers('ECDHE+AESGCM:ECDHE+CHACHA20:DHE+AESGCM:DHE+CHACHA20:!aNULL:!MD5:!DSS')
    context.options |= ssl.OP_NO_TLSv1 | ssl.OP_NO_TLSv1_1 | ssl.OP_NO_TLSv1_2  # Force TLS 1.3
    
    return context

def create_client_ssl_context(
    verify_cert=False,
    certfile=CERT_FILE,
    min_version=ssl.TLSVersion.TLSv1_3
):
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.minimum_version = min_version
    
    if verify_cert:
        # Verify server certificate (production)
        context.check_hostname = True
        context.verify_mode = ssl.CERT_REQUIRED
        if os.path.exists(certfile):
            context.load_verify_locations(certfile)
    else:
        # Skip verification (self-signed cert, testing only)
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE
    
    # Security settings
    context.set_ciphers('ECDHE+AESGCM:ECDHE+CHACHA20:DHE+AESGCM:DHE+CHACHA20:!aNULL:!MD5:!DSS')
    
    return context

def wrap_server_socket(server_socket, ssl_context):
    
    return ssl_context.wrap_socket(server_socket, server_side=True)

def wrap_client_socket(client_socket, ssl_context, server_hostname="localhost"):
    
    return ssl_context.wrap_socket(client_socket, server_hostname=server_hostname)

def get_connection_info(ssl_socket):
    
    try:
        cipher = ssl_socket.cipher()
        version = ssl_socket.version()
        return {
            "tls_version": version,
            "cipher_name": cipher[0] if cipher else None,
            "cipher_bits": cipher[2] if cipher else None,
            "protocol": cipher[1] if cipher else None,
        }
    except Exception as e:
        return {"error": str(e)}
