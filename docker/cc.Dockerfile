# SPDX-License-Identifier: BSD-2-Clause-Patent
# Native arm64 compiler for partio (static, runs on the tablet's Android)
FROM y700-fetch:local
RUN rm -f /etc/apt/sources.list.d/* && printf 'deb https://mirrors.tuna.tsinghua.edu.cn/debian trixie main\ndeb https://mirrors.tuna.tsinghua.edu.cn/debian trixie-updates main\ndeb https://mirrors.tuna.tsinghua.edu.cn/debian-security trixie-security main\n' > /etc/apt/sources.list \
 && apt-get -o Acquire::Retries=2 update && apt-get install -y --no-install-recommends gcc libc6-dev python3 diffutils && rm -rf /var/lib/apt/lists/*
