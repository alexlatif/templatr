# Ship supplies an approved immutable Linux/amd64 Debian-compatible base with
# /usr/bin/python3, CA certificates and the shared libraries of the staged ELF files.
ARG RUNTIME_BASE
FROM ${RUNTIME_BASE} AS controller
COPY controller/harness controller/hound-stdio /opt/harness/bin/
COPY controller/web/ /opt/harness/web/
USER 22001:22001
ENTRYPOINT ["/opt/harness/bin/harness"]

FROM ${RUNTIME_BASE} AS funds
COPY funds/harness-authority /opt/harness/bin/
USER 22002:22002
ENTRYPOINT ["/opt/harness/bin/harness-authority"]
