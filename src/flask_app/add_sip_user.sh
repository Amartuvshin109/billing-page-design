#!/bin/bash

###############################################
# Asterisk SIP User Auto-Creation Script
# Version: 2.1.0
# Usage: ./add_sip_user.sh <phone_number>
###############################################

# Check if phone number provided
if [ -z "$1" ]; then
    echo "Error: Phone number required"
    echo "Usage: $0 <phone_number>"
    exit 1
fi

PHONE=$1
SIP_SECRET=$(openssl rand -base64 12 | tr -dc 'a-zA-Z0-9' | head -c 16)

# Asterisk configuration files
PJSIP_CONF="/etc/asterisk/pjsip.conf"
EXTENSIONS_CONF="/etc/asterisk/extensions.conf"

# Backup configuration files
cp $PJSIP_CONF ${PJSIP_CONF}.backup.$(date +%Y%m%d_%H%M%S)

# Check if user already exists
if grep -q "\[${PHONE}\]" $PJSIP_CONF; then
    echo "Error: SIP user $PHONE already exists"
    exit 2
fi

# Add PJSIP endpoint configuration
cat >> $PJSIP_CONF << EOF

;===============================================
; Auto-generated SIP User: $PHONE
;===============================================
[${PHONE}]
type=endpoint
context=from-internal
disallow=all
allow=ulaw
allow=alaw
allow=g729
auth=${PHONE}
aors=${PHONE}
direct_media=no
ice_support=yes
force_rport=yes
rewrite_contact=yes

[${PHONE}]
type=auth
auth_type=userpass
username=${PHONE}
password=${SIP_SECRET}

[${PHONE}]
type=aor
max_contacts=3
remove_existing=yes
qualify_frequency=60

EOF

echo "✅ SIP user $PHONE created successfully"
echo "   Username: $PHONE"
echo "   Password: $SIP_SECRET"

# Reload Asterisk PJSIP
asterisk -rx "pjsip reload" > /dev/null 2>&1

# Return secret for Flask to save
echo "$SIP_SECRET"

exit 0
