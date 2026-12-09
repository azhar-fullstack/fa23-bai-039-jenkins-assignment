# Jenkins inbound Agent image with Python (FA23-BAI-039)
FROM jenkins/inbound-agent:latest-jdk21

USER root
RUN apt-get update \
 && apt-get install -y --no-install-recommends python3 python3-venv python3-pip curl \
 && rm -rf /var/lib/apt/lists/*
COPY entrypoint.sh /usr/local/bin/fa23-agent-entrypoint.sh
RUN chmod 755 /usr/local/bin/fa23-agent-entrypoint.sh

USER jenkins
WORKDIR /home/jenkins/agent
ENTRYPOINT ["/usr/local/bin/fa23-agent-entrypoint.sh"]
