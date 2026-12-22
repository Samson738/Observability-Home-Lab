#!/bin/bash
# User data for lab-b: serves a test page on port 8080 as a systemd service.
mkdir -p /srv/lab && echo 'hello from lab-b' > /srv/lab/index.html
cat > /etc/systemd/system/labweb.service <<'EOF'
[Unit]
Description=Lab web server
After=network.target
[Service]
WorkingDirectory=/srv/lab
ExecStart=/usr/bin/python3 -m http.server 8080
Restart=always
[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload
systemctl enable --now labweb
