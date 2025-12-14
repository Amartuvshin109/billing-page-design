#!/bin/bash

# Make all .sh files executable

echo "🔧 Setting execute permissions for shell scripts..."

chmod +x START_SERVER.sh
chmod +x RUN_MIGRATION.sh
chmod +x setup_oauth.sh

echo "✅ Done! You can now run:"
echo "   ./START_SERVER.sh"
echo "   ./RUN_MIGRATION.sh"
echo "   ./setup_oauth.sh"
