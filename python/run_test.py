# """Quick test runner for reversetok (unit tests + offline checks + live TikTok API)."""
# from __future__ import annotations

# import argparse
# import subprocess
# import sys
# import time
# from pathlib import Path
# from urllib.parse import urlencode

# from reversetok import (
#     MetaSecSigner,
#     WreqClient,
#     decrypt_argus,
#     f3_is_valid,
#     synthesize_f3,
#     tt_decrypt_gzip,
#     tt_encrypt_gzip,
# )
# from reversetok.crypto import ProtoReader

# ROOT = Path(__file__).resolve().parent

# DEFAULT_DEVICE = {
#     "deviceId": "7712383534417413645",
#     "installId": "7712383629149767437",
# }
# HOST_CORE = "api16-core-useast5.tiktokv.us"
# HOST_NORMAL = "api16-normal-useast5.tiktokv.us"
# SEC_USER_ID = "MS4wLjABAAAAxkHszv9677c7ljATmGpmXGuPJehWOvAN8aQP15F8Cp8DeIFU-bXyUi8zEVJhQo-b"
# SAMPLE_AWEME_ID = "7711748214646476052"

# DEFAULT_QUERY = [
#     ("teen_mode_status", "0"), ("ftc_child_mode", "-1"), ("is_new_user", "0"),
#     ("device_platform", "android"), ("os", "android"), ("ssmix", "a"),
#     ("_rticket", "0"), ("cdid", "0c47bcbb-a6e4-4700-9e1f-a9ff6c65bd0d"),
#     ("channel", "googleplay"), ("aid", "1233"), ("app_name", "musical_ly"),
#     ("version_code", "480002"), ("version_name", "48.0.2"),
#     ("manifest_version_code", "2024800020"), ("update_version_code", "2024800020"),
#     ("ab_version", "48.0.2"), ("resolution", "900*1600"), ("dpi", "320"),
#     ("device_type", "SM-A156E"), ("device_brand", "Samsung"), ("language", "en"),
#     ("os_api", "32"), ("os_version", "12"), ("ac", "wifi"), ("is_pad", "0"),
#     ("app_type", "normal"), ("sys_region", "US"), ("last_install_time", "1795679270"),
#     ("mcc_mnc", "31001"), ("timezone_name", "Asia/Bangkok"),
#     ("carrier_region_v2", "302"), ("app_language", "en"), ("carrier_region", "US"),
#     ("timezone_offset", "25200"), ("host_abi", "arm64-v8a"), ("locale", "en"),
#     ("ac2", "wifi5g"), ("uoo", "0"), ("op_region", "US"), ("build_number", "48.0.2"),
#     ("region", "US"), ("ts", "0"), ("iid", DEFAULT_DEVICE["installId"]),
#     ("device_id", DEFAULT_DEVICE["deviceId"]), ("openudid", "5a4175ab83d9deb7"),
# ]

# DEFAULT_HEADERS = {
#     "rpc-persist-pyxis-policy-v-tnc": "1",
#     "accept-encoding": "gzip",
#     "x-tt-dm-status": "login=0;ct=1;rt=6",
#     "x-ss-req-ticket": "0",
#     "cookie": (
#         "store-idc=useast5; tt-target-idc=useast5; "
#         "msToken=gydXjOQQQEWBllDxsuxQi0yvFfe3yRjx4Oo12SObNF37kwrxszpjT4PKnzHlSBp7UBHq-"
#         "8hRWMqzjC0w8Vosp_RFMSfjgv1kVHRGr_8eo7kXeLAEqQ==; "
#         "odin_tt=1e7dfc9c58912c4472ed87d73263f77bc1b82037e1d569f689166ab8c84f38f8932423bdd"
#         "c423ef7a4b1e7f0b51dc6f1b5994ef3d0a18502d4a4a701bef9b5a1bee83282a09a38c2873ce613d"
#         "dcbcc4b; reg-store-region=US"
#     ),
#     "user-agent": (
#         "com.zhiliaoapp.musically/2024800020 (Linux; U; Android 12; en_US; "
#         "SM-A156E; Build/V417IR;tt-ok/3.12.13.21)"
#     ),
#     "x-tt-store-region": "us",
#     "x-tt-store-region-src": "did",
#     "sdk-version": "2",
#     "passport-sdk-version": "1",
#     "x-vc-bdturing-sdk-version": "2.4.4.i18n",
# }


# def run_offline_check() -> bool:
#     print("[1/3] Offline signer, f3 ticket & TTEncrypt check")
#     signer = MetaSecSigner(DEFAULT_DEVICE)
#     signed = signer.sign_headers(f"https://{HOST_CORE}/aweme/v1/aweme/post/?aid=1233")
#     proto = decrypt_argus(signed["X-Argus"])
#     reader = ProtoReader(proto)
#     fields = {}
#     while (item := reader.next_field()) is not None:
#         fields[item[0]] = item[2]

#     assert f3_is_valid(fields[3]), f"invalid f3: 0x{fields[3]:08x}"
#     assert fields[7] == b"48.0.2", f"unexpected app version: {fields[7]!r}"
#     assert all(f3_is_valid(synthesize_f3()) for _ in range(100))

#     sample = b'{"magic_tag":"ss_app_log"}'
#     assert tt_decrypt_gzip(tt_encrypt_gzip(sample)) == sample
#     print(f"  [OK] X-Argus ({len(signed['X-Argus'])} chars), f3=0x{fields[3]:08x}, TTEncrypt round-trip OK")
#     return True


# def run_unit_tests() -> bool:
#     print("[2/3] Running unit tests")
#     proc = subprocess.run(
#         [sys.executable, "-m", "unittest", "discover", "-s", str(ROOT / "tests")],
#         cwd=str(ROOT),
#     )
#     return proc.returncode == 0


# def run_live_check() -> bool:
#     print("[3/3] Live TikTok API check (via WreqClient)")
#     if WreqClient is None:
#         print("  [SKIP] wreq is not installed in this Python interpreter (use Python 3.12+).")
#         return False

#     client = WreqClient(DEFAULT_DEVICE, headers=DEFAULT_HEADERS)
#     now = int(time.time())
#     base_q = [
#         (k, str(now * 1000) if k == "_rticket" else str(now) if k == "ts" else v)
#         for k, v in DEFAULT_QUERY
#     ]

#     ok = True
#     url_post = f"https://{HOST_CORE}/aweme/v1/aweme/post/?" + urlencode(
#         base_q + [("sec_user_id", SEC_USER_ID), ("count", "10"), ("max_cursor", "0")]
#     )
#     r_post = client.get(url_post)
#     if r_post.ok and r_post.text:
#         items = r_post.json().get("aweme_list", [])
#         print(f"  [OK] /aweme/v1/aweme/post/   -> HTTP {r_post.status}, {len(r_post.text)} chars, {len(items)} items")
#     else:
#         print(f"  [FAIL] /aweme/v1/aweme/post/ -> HTTP {r_post.status}, {len(r_post.text)} chars")
#         ok = False

#     url_detail = f"https://{HOST_NORMAL}/aweme/v1/aweme/detail/?" + urlencode(
#         base_q + [("aweme_id", SAMPLE_AWEME_ID)]
#     )
#     r_detail = client.get(url_detail)
#     if r_detail.ok and r_detail.text:
#         aweme = r_detail.json().get("aweme_detail", {})
#         print(f"  [OK] /aweme/v1/aweme/detail/ -> HTTP {r_detail.status}, {len(r_detail.text)} chars, id={aweme.get('aweme_id')}")
#     else:
#         print(f"  [FAIL] /aweme/v1/aweme/detail/ -> HTTP {r_detail.status}, {len(r_detail.text)} chars")
#         ok = False

#     return ok


# def main() -> int:
#     parser = argparse.ArgumentParser(description="Run reversetok tests")
#     parser.add_argument("--offline", action="store_true", help="Only run offline signer/TTEncrypt check")
#     parser.add_argument("--unit", action="store_true", help="Only run unittest suite")
#     parser.add_argument("--live", action="store_true", help="Only run live TikTok API check")
#     args = parser.parse_args()

#     run_all = not (args.offline or args.unit or args.live)
#     ok = True
#     if run_all or args.offline:
#         ok = run_offline_check() and ok
#     if run_all or args.unit:
#         ok = run_unit_tests() and ok
#     if run_all or args.live:
#         ok = run_live_check() and ok

#     print("\nALL TESTS PASSED" if ok else "\nSOME TESTS FAILED")
#     return 0 if ok else 1


# if __name__ == "__main__":
#     raise SystemExit(main())

import requests

cookies = {
    '_ttdl_sid': 'a80588aea7fe40c65479c13d611b9c68',
}

headers = {
    'Accept': '*/*',
    'Accept-Language': 'vi-VN,vi;q=0.9,fr-FR;q=0.8,fr;q=0.7,en-US;q=0.6,en;q=0.5,zh-CN;q=0.4,zh;q=0.3',
    'Connection': 'keep-alive',
    'Content-Type': 'application/json',
    'DNT': '1',
    'Origin': 'http://127.0.0.1:8000',
    'Referer': 'http://127.0.0.1:8000/v3/',
    'Sec-Fetch-Dest': 'empty',
    'Sec-Fetch-Mode': 'cors',
    'Sec-Fetch-Site': 'same-origin',
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36',
    'X-Page-Token': 'c5a72910c3ae.1795837676.7tpYaeb7cnodgmUjQebBamhpTffMKeNGrIpY_llCs6o',
    'X-Requested-With': 'XMLHttpRequest',
    'sec-ch-ua': '"Chromium";v="158", "Not.A/Brand";v="24", "Google Chrome";v="158"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Windows"',
    # 'Cookie': '_ttdl_sid=a80588aea7fe40c65479c13d611b9c68',
}

json_data = {
    'input': 'tiktok.com/@thuythuy_0501',
    'count': 12,
}

response = requests.post('http://127.0.0.1:8000/v3/_x/profile/', cookies=cookies, headers=headers, json=json_data)
print(response.text)
# Note: json_data will not be serialized by requests
# exactly as it was in the original request.
#data = '{"input":"tiktok.com/@thuythuy_0501","count":12}'
#response = requests.post('http://127.0.0.1:8000/v3/_x/profile/', cookies=cookies, headers=headers, data=data)