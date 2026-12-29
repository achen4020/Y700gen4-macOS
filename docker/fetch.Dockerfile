# SPDX-License-Identifier: BSD-2-Clause-Patent
FROM debian:trixie-slim
RUN apt-get update -qq && apt-get install -y -qq --no-install-recommends python3 python3-cryptography liblzfse1 ca-certificates git zstd >/dev/null && rm -rf /var/lib/apt/lists/*
