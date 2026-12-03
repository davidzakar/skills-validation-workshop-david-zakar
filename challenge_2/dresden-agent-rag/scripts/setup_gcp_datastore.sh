#!/bin/bash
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

set -euo pipefail

PROJECT_ID="${GOOGLE_CLOUD_PROJECT:-qwiklabs-gcp-00-b37a31a66896}"
LOCATION="global"
BUCKET_NAME="${PROJECT_ID}-dresden-faqs"
DATASTORE_ID="dresden-faqs-datastore"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
FAQS_DIR="${PROJECT_ROOT}/data/faqs"

echo "=========================================================="
echo " Dresden Files Agent - GCP Vertex AI Search Datastore Setup"
echo "=========================================================="
echo "Project ID:    ${PROJECT_ID}"
echo "Bucket:        gs://${BUCKET_NAME}"
echo "Datastore ID:  ${DATASTORE_ID}"
echo "FAQs Dir:      ${FAQS_DIR}"
echo "=========================================================="

# 1. Enable required Google Cloud APIs
echo -e "\n[1/4] Enabling Google Cloud APIs (Discovery Engine & Cloud Storage)..."
gcloud services enable discoveryengine.googleapis.com storage.googleapis.com --project="${PROJECT_ID}"

# 2. Create GCS Bucket and upload FAQ files
echo -e "\n[2/4] Creating Cloud Storage bucket and uploading 20 FAQ files..."
if ! gcloud storage buckets describe "gs://${BUCKET_NAME}" --project="${PROJECT_ID}" &>/dev/null; then
    gcloud storage buckets create "gs://${BUCKET_NAME}" --project="${PROJECT_ID}" --location="us-central1"
fi

gcloud storage cp "${FAQS_DIR}"/*.md "gs://${BUCKET_NAME}/faqs/"

echo "Uploaded $(ls -1 "${FAQS_DIR}"/*.md | wc -l) files to gs://${BUCKET_NAME}/faqs/"

# 3. Datastore Creation Instructions / Automated Call
echo -e "\n[3/4] Provisioning Vertex AI Search / Discovery Engine Datastore..."
echo "To create the datastore in the Google Cloud Console:"
echo " 1. Go to: https://console.cloud.google.com/gen-app-builder/data-stores?project=${PROJECT_ID}"
echo " 2. Click 'Create Data Store'."
echo " 3. Select 'Cloud Storage' as the data source."
echo " 4. Choose 'Unstructured documents' (markdown, txt, pdf)."
echo " 5. Enter the GCS URI: gs://${BUCKET_NAME}/faqs/*"
echo " 6. Set Data Store Name: ${DATASTORE_ID}"
echo " 7. Click Create and wait for the import to index the 20 FAQ files."

# 4. Generate the Datastore Resource ID
DATASTORE_RESOURCE_NAME="projects/${PROJECT_ID}/locations/${LOCATION}/collections/default_collection/dataStores/${DATASTORE_ID}"

echo -e "\n[4/4] Environment Configuration"
echo "Once the datastore finishes indexing, set this in your .env file:"
echo "VERTEX_SEARCH_DATASTORE_ID=${DATASTORE_RESOURCE_NAME}"

# Prompt to append to .env if desired
ENV_FILE="${PROJECT_ROOT}/.env"
if [ -f "${ENV_FILE}" ]; then
    if ! grep -q "VERTEX_SEARCH_DATASTORE_ID" "${ENV_FILE}"; then
        echo -e "\n# Vertex AI Search Datastore\n# VERTEX_SEARCH_DATASTORE_ID=${DATASTORE_RESOURCE_NAME}" >> "${ENV_FILE}"
        echo "Added placeholder to ${ENV_FILE}"
    fi
fi

echo -e "\nDone! You can now run the agent with both Local RAG and Cloud Datastore grounding."
