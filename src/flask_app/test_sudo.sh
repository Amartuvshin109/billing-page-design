#!/bin/bash
################################################################################
# Test Sudo Configuration
################################################################################

echo "🔧 Testing sudo configuration..."
echo ""

# Test 1: Check if script exists
SCRIPT_PATH="/billing/web/src/flask_app/asterisk_file_helper.sh"

if [ -f "$SCRIPT_PATH" ]; then
    echo "✅ Script exists: $SCRIPT_PATH"
else
    echo "❌ Script NOT found: $SCRIPT_PATH"
    exit 1
fi

# Test 2: Check if executable
if [ -x "$SCRIPT_PATH" ]; then
    echo "✅ Script is executable"
else
    echo "⚠️  Script NOT executable. Making executable..."
    chmod +x "$SCRIPT_PATH"
    echo "✅ Done: chmod +x"
fi

# Test 3: Check sudoers config
echo ""
echo "🔍 Checking sudoers configuration..."
sudo -l | grep asterisk_file_helper.sh

if [ $? -eq 0 ]; then
    echo "✅ Sudoers config OK"
else
    echo "❌ Sudoers config MISSING!"
    echo ""
    echo "📋 Run this command to fix:"
    echo ""
    echo "sudo bash -c 'cat > /etc/sudoers.d/asterisk << EOF"
    echo "$USER ALL=(ALL) NOPASSWD: /bin/bash $SCRIPT_PATH *"
    echo "$USER ALL=(ALL) NOPASSWD: /usr/sbin/asterisk"
    echo "EOF'"
    echo ""
    echo "sudo chmod 440 /etc/sudoers.d/asterisk"
    exit 1
fi

# Test 4: Try running script
echo ""
echo "🧪 Testing script execution..."
sudo bash "$SCRIPT_PATH" list

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Script execution: OK"
else
    echo ""
    echo "❌ Script execution: FAILED"
    exit 1
fi

echo ""
echo "=" "=" "=" "=" "=" "=" "=" "=" "=" "="
echo "✅ ALL TESTS PASSED!"
echo "=" "=" "=" "=" "=" "=" "=" "=" "=" "="
