#!/usr/bin/env bash
# FTP helper for dogfoodandfun.com
# Usage:
#   ftp.sh ls [remote_path]              - list directory
#   ftp.sh upload <local_file> <remote>  - upload file
#   ftp.sh download <remote> <local>     - download file
#   ftp.sh delete <remote_file>          - delete file
#   ftp.sh mkdir <remote_path>           - create directory

FTP_HOST="${FTP_HOST:-dogfoodandfun.com}"
FTP_USER="${FTP_USER:?Set FTP_USER env var}"
FTP_PASS="${FTP_PASS:?Set FTP_PASS env var}"

CMD="${1:-ls}"

case "$CMD" in
  ls)
    REMOTE="${2:-/}"
    curl -s "ftp://${FTP_HOST}${REMOTE}" --user "${FTP_USER}:${FTP_PASS}" -l
    ;;
  upload)
    LOCAL="$2"
    REMOTE="$3"
    if [ -z "$LOCAL" ] || [ -z "$REMOTE" ]; then
      echo "Usage: ftp.sh upload <local_file> <remote_path>"
      exit 1
    fi
    curl -s -T "$LOCAL" "ftp://${FTP_HOST}${REMOTE}" --user "${FTP_USER}:${FTP_PASS}"
    echo "Uploaded: $LOCAL -> ftp://${FTP_HOST}${REMOTE}"
    ;;
  download)
    REMOTE="$2"
    LOCAL="$3"
    if [ -z "$REMOTE" ] || [ -z "$LOCAL" ]; then
      echo "Usage: ftp.sh download <remote_path> <local_file>"
      exit 1
    fi
    curl -s "ftp://${FTP_HOST}${REMOTE}" --user "${FTP_USER}:${FTP_PASS}" -o "$LOCAL"
    echo "Downloaded: ftp://${FTP_HOST}${REMOTE} -> $LOCAL"
    ;;
  delete)
    REMOTE="$2"
    if [ -z "$REMOTE" ]; then
      echo "Usage: ftp.sh delete <remote_file>"
      exit 1
    fi
    # Extract directory and filename
    DIR=$(dirname "$REMOTE")
    curl -s -Q "DELE ${REMOTE}" "ftp://${FTP_HOST}${DIR}/" --user "${FTP_USER}:${FTP_PASS}"
    echo "Deleted: ftp://${FTP_HOST}${REMOTE}"
    ;;
  mkdir)
    REMOTE="$2"
    curl -s -Q "MKD ${REMOTE}" "ftp://${FTP_HOST}/" --user "${FTP_USER}:${FTP_PASS}"
    echo "Created dir: ftp://${FTP_HOST}${REMOTE}"
    ;;
  *)
    echo "Unknown command: $CMD"
    echo "Commands: ls, upload, download, delete, mkdir"
    exit 1
    ;;
esac
