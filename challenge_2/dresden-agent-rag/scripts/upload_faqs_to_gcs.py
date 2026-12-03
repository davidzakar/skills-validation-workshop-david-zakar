#!/usr/bin/env python3
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Uploads local Dresden Files FAQ documents to a Google Cloud Storage bucket.

Usage:
    python scripts/upload_faqs_to_gcs.py [--bucket BUCKET_NAME] [--project PROJECT_ID]
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

try:
    from google.cloud import storage
except ImportError:
    print("Error: google-cloud-storage is not installed in your active environment.")
    print("Run: pip install google-cloud-storage")
    sys.exit(1)


def upload_faqs(bucket_name: str, project_id: str, faqs_dir: Path) -> None:
    print(f"Connecting to Google Cloud Project: {project_id}")
    client = storage.Client(project=project_id)

    # Get or create bucket
    try:
        bucket = client.get_bucket(bucket_name)
        print(f"Found existing bucket: gs://{bucket_name}")
    except Exception:
        print(f"Creating bucket gs://{bucket_name} in location us-central1...")
        bucket = client.create_bucket(bucket_name, project=project_id, location="us-central1")
        print(f"Created bucket: gs://{bucket_name}")

    faq_files = list(faqs_dir.glob("*.md"))
    if not faq_files:
        print(f"No FAQ markdown files found in {faqs_dir}")
        sys.exit(1)

    print(f"Uploading {len(faq_files)} FAQ documents to gs://{bucket_name}/faqs/ ...")
    for file_path in sorted(faq_files):
        blob_name = f"faqs/{file_path.name}"
        blob = bucket.blob(blob_name)
        blob.upload_from_filename(str(file_path), content_type="text/markdown")
        print(f"  ✓ Uploaded: {file_path.name} -> gs://{bucket_name}/{blob_name}")

    print("\nAll FAQ documents uploaded successfully!")
    print(f"GCS URI prefix: gs://{bucket_name}/faqs/")


def main() -> None:
    default_project = os.environ.get("GOOGLE_CLOUD_PROJECT", "qwiklabs-gcp-00-b37a31a66896")
    default_bucket = f"{default_project}-dresden-faqs"

    parser = argparse.ArgumentParser(description="Upload Dresden Files FAQs to GCS")
    parser.add_argument("--project", default=default_project, help="Google Cloud project ID")
    parser.add_argument("--bucket", default=default_bucket, help="Target GCS bucket name")
    parser.add_argument(
        "--faqs-dir",
        default=str(Path(__file__).resolve().parent.parent / "data" / "faqs"),
        help="Path to local FAQ documents",
    )
    args = parser.parse_args()

    upload_faqs(args.bucket, args.project, Path(args.faqs_dir))


if __name__ == "__main__":
    main()
