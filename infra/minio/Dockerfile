FROM python:3.14.10-slim-bookworm AS assembly
COPY minio /minio
RUN chmod 0755 /minio && mkdir /minio-data && chown 10001:10001 /minio-data

FROM scratch
COPY --from=assembly /minio /minio
COPY --from=assembly --chown=10001:10001 /minio-data /data
COPY LICENSE /licenses/minio/LICENSE
COPY manifest.json /licenses/minio/source-manifest.json
USER 10001:10001
ENTRYPOINT ["/minio"]
CMD ["--config-dir", "/data/.minio", "server", "/data", "--address", ":9000", "--console-address", ":9001"]
