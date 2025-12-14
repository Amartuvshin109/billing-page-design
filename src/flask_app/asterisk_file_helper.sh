#!/bin/bash
################################################################################
# Asterisk File Helper - SIP Account үүсгэх (FILE MODE)
################################################################################
# Permission асуудлыг шийдэх - sudo-ээр ажиллана
# Usage:
#   sudo bash asterisk_file_helper.sh create <username> <display_name> <account_type>
#   sudo bash asterisk_file_helper.sh delete <username>
################################################################################

set -e  # Exit on error

SIP_CONF="/etc/asterisk/sip.conf"
EXTENSIONS_CONF="/etc/asterisk/extensions.conf"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if running as root
if [[ $EUID -ne 0 ]]; then
   echo -e "${RED}❌ This script must be run as root (use sudo)${NC}" 
   exit 1
fi

function create_sip_account() {
    local username=$1
    local display_name=$2
    local account_type=$3
    local context="internal"
    
    echo -e "${GREEN}🔧 Creating SIP account: $username${NC}"
    
    # ========================================
    # 1. Check if user already exists
    # ========================================
    if grep -q "^\[$username\]" "$SIP_CONF"; then
        echo -e "${YELLOW}⚠️  SIP peer '$username' already exists in sip.conf${NC}"
    else
        # ========================================
        # 2. Append to sip.conf (NO PASSWORD!)
        # ========================================
        cat >> "$SIP_CONF" << EOF

; -------- $account_type --------
[$username]
type=friend
host=dynamic
context=$context
messagecontext=sms
callerid= <$username>
nat=no
qualify=yes
insecure=invite,port  ; NO PASSWORD REQUIRED!
disallow=all
allow=ulaw,alaw

EOF
        echo -e "${GREEN}✅ Appended to $SIP_CONF${NC}"
    fi
    
    # ========================================
    # 3. Check if extension already exists
    # ========================================
    if grep -q "^exten => $username," "$EXTENSIONS_CONF"; then
        echo -e "${YELLOW}⚠️  Extension '$username' already exists in extensions.conf${NC}"
    else
        # ========================================
        # 4. Append to extensions.conf
        # ========================================
        
        # Check if [internal] context exists
        if ! grep -q "^\[internal\]" "$EXTENSIONS_CONF"; then
            # Create [internal] context
            cat >> "$EXTENSIONS_CONF" << EOF

; ========================================
; Internal context - Auto-created
; ========================================
[internal]
include => default

EOF
            echo -e "${GREEN}✅ Created [internal] context${NC}"
        fi
        
        # Append extension
        cat >> "$EXTENSIONS_CONF" << EOF
; Extension for $display_name
exten => $username,1,Dial(SIP/$username,30)
exten => $username,n,Hangup()

EOF
        echo -e "${GREEN}✅ Appended to $EXTENSIONS_CONF${NC}"
    fi
    
    # ========================================
    # 5. Reload Asterisk
    # ========================================
    echo -e "${GREEN}🔄 Reloading Asterisk...${NC}"
    asterisk -rx "sip reload" 2>/dev/null || echo -e "${YELLOW}⚠️  sip reload failed${NC}"
    asterisk -rx "dialplan reload" 2>/dev/null || echo -e "${YELLOW}⚠️  dialplan reload failed${NC}"
    
    echo -e "${GREEN}✅ SIP account created successfully!${NC}"
    echo ""
    echo -e "📞 ${GREEN}SIP Details:${NC}"
    echo "   Username: $username"
    echo "   Password: (NO PASSWORD - insecure=invite,port)"
    echo "   Context:  $context"
    echo "   Extension: $username"
    echo ""
    
    # Show SIP peer
    echo -e "${GREEN}📋 Verification:${NC}"
    asterisk -rx "sip show peer $username" 2>/dev/null || echo -e "${YELLOW}⚠️  Cannot show peer (Asterisk not running?)${NC}"
}

function delete_sip_account() {
    local username=$1
    
    echo -e "${RED}🗑️  Deleting SIP account: $username${NC}"
    
    # Backup files
    cp "$SIP_CONF" "${SIP_CONF}.bak.$(date +%Y%m%d%H%M%S)"
    cp "$EXTENSIONS_CONF" "${EXTENSIONS_CONF}.bak.$(date +%Y%m%d%H%M%S)"
    
    # Remove from sip.conf (remove section)
    sed -i "/^\[$username\]/,/^$/d" "$SIP_CONF"
    
    # Remove from extensions.conf
    sed -i "/^exten => $username,/d" "$EXTENSIONS_CONF"
    
    # Reload
    asterisk -rx "sip reload" 2>/dev/null
    asterisk -rx "dialplan reload" 2>/dev/null
    
    echo -e "${GREEN}✅ SIP account deleted${NC}"
}

function show_sip_peers() {
    echo -e "${GREEN}📋 SIP Peers:${NC}"
    asterisk -rx "sip show peers"
}

function show_extensions() {
    echo -e "${GREEN}📋 Extensions:${NC}"
    asterisk -rx "dialplan show internal"
}

# ========================================
# Main
# ========================================
case "$1" in
    create)
        if [ -z "$2" ] || [ -z "$3" ] || [ -z "$4" ]; then
            echo "Usage: $0 create <username> <display_name> <account_type>"
            echo "Example: $0 create 77120077 amaraa PREPAID"
            exit 1
        fi
        create_sip_account "$2" "$3" "$4"
        ;;
    delete)
        if [ -z "$2" ]; then
            echo "Usage: $0 delete <username>"
            exit 1
        fi
        delete_sip_account "$2"
        ;;
    list)
        show_sip_peers
        ;;
    extensions)
        show_extensions
        ;;
    *)
        echo "Usage:"
        echo "  $0 create <username> <display_name> <account_type>  - Create SIP account"
        echo "  $0 delete <username>                                 - Delete SIP account"
        echo "  $0 list                                              - List SIP peers"
        echo "  $0 extensions                                        - Show extensions"
        echo ""
        echo "Examples:"
        echo "  sudo $0 create 77120077 amaraa PREPAID"
        echo "  sudo $0 delete 77120077"
        echo "  sudo $0 list"
        exit 1
        ;;
esac
