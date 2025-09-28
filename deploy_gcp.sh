#!/bin/bash
set -Ceuo pipefail

source .env

gcloud builds submit --tag "${GCP_REGION}-docker.pkg.dev/${PROJECT_ID}/main/${CONTAINER_NAME}" --project "${PROJECT_ID}"
gcloud run deploy "${CONTAINER_NAME}" --image "${GCP_REGION}-docker.pkg.dev/${PROJECT_ID}/main/${CONTAINER_NAME}" --platform managed --region "${GCP_REGION}"
