#!/usr/bin/env bash
# Waits for the controller, reads this node's inbound secret, then starts the Jenkins agent.
set -eu
: "${JENKINS_URL:?}" "${JENKINS_AGENT_NAME:?}" "${JENKINS_ADMIN_ID:?}" "${JENKINS_ADMIN_PASSWORD:?}"

echo "[fa23-bai-039] waiting for controller ${JENKINS_URL} ..."
SECRET=""
while [ -z "$SECRET" ]; do
  SECRET=$(curl -fsS -u "${JENKINS_ADMIN_ID}:${JENKINS_ADMIN_PASSWORD}" \
      "${JENKINS_URL}/computer/${JENKINS_AGENT_NAME}/jenkins-agent.jnlp" 2>/dev/null \
      | grep -oE '[0-9a-f]{64}' | head -n1 || true)
  [ -z "$SECRET" ] && sleep 5
done
echo "[fa23-bai-039] got secret for node ${JENKINS_AGENT_NAME}, connecting ..."
export JENKINS_SECRET="$SECRET"
exec /usr/local/bin/jenkins-agent "$@"
