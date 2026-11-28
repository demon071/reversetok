"""reversetok Python package — pure-Python TikTok 48.0.2 signing, TTEncrypt, registration, and signup."""
from __future__ import annotations

from .crypto import (
    VERSION,
    DynamicFieldsDict,
    DynTailDict,
    SignOutputDict,
    decrypt_argus,
    dyn_encode,
    encrypt_argus,
    f3_is_valid,
    gorgon,
    ladon,
    sign_request,
    sm3,
    synthesize_f3,
)
from .dynamic import extract_dynamic_fields
from .profiles import build_common_params, build_registration_header, build_user_agent, with_common_params
from .signer import MetaSecSigner
from .ttencrypt import tt_decrypt, tt_decrypt_gzip, tt_encrypt, tt_encrypt_gzip

try:
    from .registration import DEFAULT_REGISTRATION_URL, DeviceRegistrationClient, RegistrationResponseError
    from .signup import SignupClient, SignupError, mix_decode, mix_encode
    from .wreq_client import WreqClient, WreqResponse, WreqSession
except ModuleNotFoundError as _wreq_exc:
    if _wreq_exc.name != "wreq":
        raise
    DEFAULT_REGISTRATION_URL = "https://log-va.tiktokv.com/service/2/device_register/"
    DeviceRegistrationClient = None  # type: ignore[assignment]
    RegistrationResponseError = None  # type: ignore[assignment]
    SignupClient = None  # type: ignore[assignment]
    SignupError = None  # type: ignore[assignment]
    WreqClient = None  # type: ignore[assignment]
    WreqResponse = None  # type: ignore[assignment]
    WreqSession = None  # type: ignore[assignment]

    def mix_encode(value: str) -> str:
        return bytes(byte ^ 5 for byte in value.encode("utf-8")).hex()

    def mix_decode(value: str) -> str:
        return bytes(byte ^ 5 for byte in bytes.fromhex(value)).decode("utf-8")

__all__ = [
    "DEFAULT_REGISTRATION_URL",
    "DeviceRegistrationClient",
    "DynTailDict",
    "DynamicFieldsDict",
    "MetaSecSigner",
    "RegistrationResponseError",
    "SignOutputDict",
    "SignupClient",
    "SignupError",
    "VERSION",
    "WreqClient",
    "WreqResponse",
    "WreqSession",
    "build_common_params",
    "build_registration_header",
    "build_user_agent",
    "decrypt_argus",
    "dyn_encode",
    "encrypt_argus",
    "extract_dynamic_fields",
    "f3_is_valid",
    "gorgon",
    "ladon",
    "mix_decode",
    "mix_encode",
    "sign_request",
    "sm3",
    "synthesize_f3",
    "tt_decrypt",
    "tt_decrypt_gzip",
    "tt_encrypt",
    "tt_encrypt_gzip",
    "with_common_params",
]
