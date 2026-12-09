# Jenkins Controller image (FA23-BAI-039)
# jenkins/jenkins:lts-jdk17 is no longer updated (last tag March 2026), so the current LTS on JDK 21 is used.
FROM jenkins/jenkins:lts-jdk21

# Skip the setup wizard: configuration comes from Configuration as Code (casc.yaml)
ENV JAVA_OPTS="-Djenkins.install.runSetupWizard=false"

COPY plugins.txt /usr/share/jenkins/ref/plugins.txt
RUN jenkins-plugin-cli --plugin-file /usr/share/jenkins/ref/plugins.txt

COPY casc.yaml /var/jenkins_casc/casc.yaml
