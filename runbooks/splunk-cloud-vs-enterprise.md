# Splunk Cloud and Splunk Enterprise: what I saw

From my home lab: one Enterprise server ([Block 0](../00-splunk-server/README.md)) and one Cloud free trial ([Block 5](../05-splunk-cloud/README.md)).

## Who runs the servers

- **Enterprise:** me. I launched the EC2 instance, added swap, created the `splunk` user, installed from the tarball and set it to start through systemd.
- **Cloud:** Splunk. I had no server to install or log in to.

## How you change configuration

- **Enterprise:** Splunk Web and the server itself. For example, I looked up the HEC token's configuration with `btool` on the server.
- **Cloud:** in my lab, Splunk Web only: the index, the token, the alert and the dashboard.

## How data gets in

- **Enterprise:** HEC on port 8088 of my server. I enabled port 9997 for forwarders but installed none.
- **Cloud:** HEC on an `inputs.` host name, port 8088, sent from my EC2 instance over the internet.

## What the trial could not do

- Install ITSI: the app page asks for a support case.
- Present a certificate that matches the HEC host name.
