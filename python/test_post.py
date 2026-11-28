"""Gọi API /aweme/v1/aweme/post/ bằng reversetok."""
from __future__ import annotations

import sys
import time
from urllib.parse import urlencode

from reversetok import WreqClient

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HOST_CORE = "api16-core-useast5.tiktokv.us"

PERSONA = {
    "deviceId": "7712383534417413645",
    "installId": "7712383629149767437",
}

DEFAULT_QUERY = [
    ("teen_mode_status", "0"), ("ftc_child_mode", "-1"), ("is_new_user", "0"),
    ("device_platform", "android"), ("os", "android"), ("ssmix", "a"),
    ("_rticket", "0"), ("cdid", "0c47bcbb-a6e4-4700-9e1f-a9ff6c65bd0d"),
    ("channel", "googleplay"), ("aid", "1233"), ("app_name", "musical_ly"),
    ("version_code", "480002"), ("version_name", "48.0.2"),
    ("manifest_version_code", "2024800020"), ("update_version_code", "2024800020"),
    ("ab_version", "48.0.2"), ("resolution", "900*1600"), ("dpi", "320"),
    ("device_type", "SM-A156E"), ("device_brand", "Samsung"), ("language", "en"),
    ("os_api", "32"), ("os_version", "12"), ("ac", "wifi"), ("is_pad", "0"),
    ("app_type", "normal"), ("sys_region", "US"), ("last_install_time", "1795679270"),
    ("mcc_mnc", "31001"), ("timezone_name", "Asia/Bangkok"),
    ("carrier_region_v2", "302"), ("app_language", "en"), ("carrier_region", "US"),
    ("timezone_offset", "25200"), ("host_abi", "arm64-v8a"), ("locale", "en"),
    ("ac2", "wifi5g"), ("uoo", "0"), ("op_region", "US"), ("build_number", "48.0.2"),
    ("region", "US"), ("ts", "0"), ("iid", PERSONA["installId"]),
    ("device_id", PERSONA["deviceId"]), ("openudid", "5a4175ab83d9deb7"),
]

DEFAULT_HEADERS = {
    "rpc-persist-pyxis-policy-v-tnc": "1",
    "accept-encoding": "gzip",
    "x-tt-dm-status": "login=0;ct=1;rt=6",
    "x-ss-req-ticket": "0",
    "cookie": (
        "store-idc=useast5; tt-target-idc=useast5; "
        "msToken=gydXjOQQQEWBllDxsuxQi0yvFfe3yRjx4Oo12SObNF37kwrxszpjT4PKnzHlSBp7UBHq-"
        "8hRWMqzjC0w8Vosp_RFMSfjgv1kVHRGr_8eo7kXeLAEqQ==; "
        "odin_tt=1e7dfc9c58912c4472ed87d73263f77bc1b82037e1d569f689166ab8c84f38f8932423bdd"
        "c423ef7a4b1e7f0b51dc6f1b5994ef3d0a18502d4a4a701bef9b5a1bee83282a09a38c2873ce613d"
        "dcbcc4b; reg-store-region=US"
    ),
    "user-agent": (
        "com.zhiliaoapp.musically/2024800020 (Linux; U; Android 12; en_US; "
        "SM-A156E; Build/V417IR;tt-ok/3.12.13.21)"
    ),
    "x-tt-store-region": "us",
    "x-tt-store-region-src": "did",
    "sdk-version": "2",
    "passport-sdk-version": "1",
    "x-vc-bdturing-sdk-version": "2.4.4.i18n",
}


def get_post(sec_user_id: str, count: int = 10, max_cursor: int = 0) -> dict:
    """Lấy danh sách video (/aweme/v1/aweme/post/) của một user."""
    now = int(time.time())
    query = [
        (k, str(now * 1000) if k == "_rticket" else str(now) if k == "ts" else v)
        for k, v in DEFAULT_QUERY
    ]
    query.extend([
        ("sec_user_id", sec_user_id),
        ("count", str(count)),
        ("max_cursor", str(max_cursor)),
    ])
    url = f"https://{HOST_CORE}/aweme/v1/aweme/post/?{urlencode(query)}"

    client = WreqClient(PERSONA, headers=DEFAULT_HEADERS)
    resp = client.get(url)
    if not resp.ok or not resp.text:
        raise RuntimeError(f"HTTP {resp.status}, body={len(resp.text)} chars")
    return resp.json()


if __name__ == "__main__":
    sec_uid = (
        sys.argv[1]
        if len(sys.argv) > 1
        else "MS4wLjABAAAAxkHszv9677c7ljATmGpmXGuPJehWOvAN8aQP15F8Cp8DeIFU-bXyUi8zEVJhQo-b"
    )
    data = get_post(sec_uid, count=10, max_cursor=0)
    awemes = data.get("aweme_list") or []
    print(f"Status: {data.get('status_code')} | Videos: {len(awemes)} | has_more: {data.get('has_more')} | next_cursor: {data.get('max_cursor')}")
    for i, item in enumerate(awemes, 1):
        stats = item.get("statistics") or {}
        desc = (item.get("desc") or "").replace("\n", " ")[:60]
        print(f"{i:2d}. {item.get('aweme_id')} | views={stats.get('play_count')} | likes={stats.get('digg_count')} | {desc}")
