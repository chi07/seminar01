#!/bin/sh
set -eu

project=seminar01-515622
zone=asia-southeast1-a
cluster=smarttools-seminar
pool=demo

case "${1:-}" in
  boot) nodes=1 ;;
  pause) nodes=0 ;;
  status)
    gcloud container clusters describe "$cluster" --project="$project" --location="$zone" \
      --format='value(status)'
    groups=$(gcloud container node-pools describe "$pool" --cluster="$cluster" \
      --project="$project" --location="$zone" --format='value(instanceGroupUrls[].join(","))')
    old_ifs=$IFS
    IFS=,
    set -- $groups
    IFS=$old_ifs
    test "$#" -eq 2
    for group_url do
      group_zone=${group_url#*/zones/}
      group_zone=${group_zone%%/*}
      printf '%s ' "$group_zone"
      gcloud compute instance-groups managed describe "${group_url##*/}" \
        --project="$project" --zone="$group_zone" \
        --format='value(targetSize,status.isStable)'
    done
    printf '%s\n' 'Columns: zone, target worker count, group stability'
    exit ;;
  *) echo "Usage: $0 boot|pause|status" >&2; exit 2 ;;
esac

gcloud container clusters resize "$cluster" --project="$project" --location="$zone" \
  --node-pool="$pool" --num-nodes="$nodes" --quiet
"$0" status
