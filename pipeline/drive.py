"""Optional — download the Drive folder with a service account (keeps the <view>/<club>/ tree).

Setup: create a service account in Google Cloud, enable the Drive API, download its JSON key and
share the Drive "Golf" folder with the service account e-mail (read access).
Requires: pip install google-api-python-client google-auth
"""
from __future__ import annotations

import io
from pathlib import Path

FOLDER_MIME = "application/vnd.google-apps.folder"


def download_folder(folder_id: str, dest: Path, credentials_json: Path) -> list[Path]:
    from google.oauth2 import service_account
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaIoBaseDownload

    creds = service_account.Credentials.from_service_account_file(
        str(credentials_json), scopes=["https://www.googleapis.com/auth/drive.readonly"])
    service = build("drive", "v3", credentials=creds, cache_discovery=False)
    downloaded: list[Path] = []

    def walk(fid: str, out: Path) -> None:
        page = None
        while True:
            resp = service.files().list(q=f"'{fid}' in parents and trashed=false", pageToken=page,
                                        fields="nextPageToken, files(id, name, mimeType, size)").execute()
            for f in resp["files"]:
                if f["mimeType"] == FOLDER_MIME:
                    walk(f["id"], out / f["name"])
                    continue
                target = out / f["name"]
                if target.exists() and target.stat().st_size == int(f.get("size", -1)):
                    continue  # already downloaded
                target.parent.mkdir(parents=True, exist_ok=True)
                with io.FileIO(target, "wb") as fh:
                    dl = MediaIoBaseDownload(fh, service.files().get_media(fileId=f["id"]))
                    done = False
                    while not done:
                        _, done = dl.next_chunk()
                downloaded.append(target)
            page = resp.get("nextPageToken")
            if not page:
                break

    walk(folder_id, dest)
    return downloaded
