#!/bin/bash
# Forms Interface Deployment Script
# This script deploys the forms-interface to the web server

set -e  # Exit on error

echo "==================================="
echo "Forms Interface Deployment Script"
echo "==================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Project directory
PROJECT_DIR="$(pwd)"
FORMS_DIR="$PROJECT_DIR/forms-interface"

# Check if we're in the right directory
if [ ! -d "$FORMS_DIR" ]; then
    echo -e "${RED}Error: forms-interface directory not found!${NC}"
    echo "Please run this script from the mcp-agent-server directory."
    exit 1
fi

# Step 1: Pull latest changes
echo -e "${YELLOW}Step 1: Pulling latest changes from git...${NC}"
git pull origin main
echo -e "${GREEN}✓ Git pull completed${NC}"
echo ""

# Step 1.5: Pre-deployment UTF-8 validation
echo -e "${YELLOW}Step 1.5: Validating UTF-8 encoding...${NC}"
if [ -f "scripts/check-encoding.sh" ]; then
    bash scripts/check-encoding.sh
    if [ $? -ne 0 ]; then
        echo -e "${RED}✗ UTF-8 validation failed. Deployment aborted.${NC}"
        exit 1
    fi
    echo -e "${GREEN}✓ UTF-8 validation passed${NC}"
else
    echo -e "${YELLOW}⚠ Warning: check-encoding.sh not found, skipping validation${NC}"
fi
echo ""

# Step 2: Detect web server
echo -e "${YELLOW}Step 2: Detecting web server...${NC}"

WEB_SERVER=""
DOC_ROOT=""

# Check for nginx
if command -v nginx &> /dev/null || docker ps | grep -q nginx; then
    WEB_SERVER="nginx"
    DOC_ROOT="/var/www/html"
    echo -e "${GREEN}✓ Detected: nginx${NC}"
fi

# Check for apache2
if command -v apache2 &> /dev/null || docker ps | grep -q apache; then
    WEB_SERVER="apache"
    DOC_ROOT="/var/www/html"
    echo -e "${GREEN}✓ Detected: Apache${NC}"
fi

# If no web server detected, ask user
if [ -z "$WEB_SERVER" ]; then
    echo -e "${YELLOW}No standard web server detected.${NC}"
    echo ""
    echo "Please choose deployment method:"
    echo "1) nginx (/var/www/html)"
    echo "2) Apache (/var/www/html)"
    echo "3) Custom directory"
    echo "4) Start standalone HTTP server (port 8080)"
    echo ""
    read -p "Enter choice (1-4): " choice

    case $choice in
        1)
            WEB_SERVER="nginx"
            DOC_ROOT="/var/www/html"
            ;;
        2)
            WEB_SERVER="apache"
            DOC_ROOT="/var/www/html"
            ;;
        3)
            read -p "Enter custom directory path: " DOC_ROOT
            WEB_SERVER="custom"
            ;;
        4)
            WEB_SERVER="standalone"
            ;;
        *)
            echo -e "${RED}Invalid choice. Exiting.${NC}"
            exit 1
            ;;
    esac
fi

echo ""

# Step 3: Deploy based on web server type
case $WEB_SERVER in
    nginx|apache|custom)
        echo -e "${YELLOW}Step 3: Deploying to $DOC_ROOT...${NC}"

        # Backup existing deployment if exists
        if [ -d "$DOC_ROOT/forms" ]; then
            echo -e "${YELLOW}Backing up existing forms directory...${NC}"
            sudo mv "$DOC_ROOT/forms" "$DOC_ROOT/forms.backup.$(date +%Y%m%d_%H%M%S)"
        fi

        # Create symbolic link
        echo -e "${YELLOW}Creating symbolic link...${NC}"
        sudo ln -sf "$FORMS_DIR" "$DOC_ROOT/forms"

        # Set permissions (KEEP USER OWNERSHIP for Git compatibility)
        echo -e "${YELLOW}Setting permissions...${NC}"
        # NO chown needed - keep user ownership (e.g., raspi:raspi)
        # Directories: 755 (rwxr-xr-x) - owner full, group/others read+execute
        sudo find "$FORMS_DIR" -type d -exec chmod 755 {} \;
        # Files: 644 (rw-r--r--) - owner read+write, group/others read-only
        sudo find "$FORMS_DIR" -type f -exec chmod 644 {} \;

        # Deploy to Cloudflare Tunnel path (port 8080 nginx)
        CLOUDFLARE_FORMS_PATH="/var/www/forms.abyz-lab.work"
        if [ -d "$CLOUDFLARE_FORMS_PATH" ]; then
            echo -e "${YELLOW}Deploying to Cloudflare Tunnel path ($CLOUDFLARE_FORMS_PATH)...${NC}"

            # Backup existing files
            sudo cp "$CLOUDFLARE_FORMS_PATH/index.html" "$CLOUDFLARE_FORMS_PATH/index.html.backup.$(date +%Y%m%d_%H%M%S)" 2>/dev/null || true

            # Copy files directly from git (preserve UTF-8 encoding)
            git show HEAD:forms-interface/index.html | sudo tee "$CLOUDFLARE_FORMS_PATH/index.html" > /dev/null
            git show HEAD:forms-interface/script.js | sudo tee "$CLOUDFLARE_FORMS_PATH/script.js" > /dev/null
            git show HEAD:forms-interface/styles.css | sudo tee "$CLOUDFLARE_FORMS_PATH/styles.css" > /dev/null

            # Set ownership and permissions
            sudo chown www-data:www-data "$CLOUDFLARE_FORMS_PATH"/*
            sudo chmod 644 "$CLOUDFLARE_FORMS_PATH"/*

            echo -e "${GREEN}✓ Cloudflare Tunnel deployment updated${NC}"
        fi

        echo -e "${GREEN}✓ Deployment completed${NC}"
        echo ""
        echo "Forms interface is now available at:"
        echo "  → https://forms.abyz-lab.work (via Cloudflare Tunnel)"
        ;;

    standalone)
        echo -e "${YELLOW}Step 3: Starting standalone HTTP server...${NC}"
        echo ""
        echo "Starting HTTP server on port 8080..."
        echo "Press Ctrl+C to stop the server"
        echo ""

        cd "$FORMS_DIR"
        python3 -m http.server 8080
        ;;
esac

# Step 4: Verify deployment
echo ""
echo -e "${YELLOW}Step 4: Verifying deployment...${NC}"

# Check Cloudflare Tunnel deployment
if [ -d "$CLOUDFLARE_FORMS_PATH" ]; then
    if [ -f "$CLOUDFLARE_FORMS_PATH/index.html" ]; then
        echo -e "${GREEN}✓ Cloudflare Tunnel files updated${NC}"
    else
        echo -e "${RED}✗ Cloudflare Tunnel files missing${NC}"
        exit 1
    fi
else
    echo -e "${YELLOW}⚠ Cloudflare Tunnel path not found: $CLOUDFLARE_FORMS_PATH${NC}"
fi

echo -e "${GREEN}✓ Deployment verification completed${NC}"

echo ""
echo -e "${GREEN}==================================="
echo "Deployment completed successfully!"
echo "===================================${NC}"
echo ""
echo "Test the form at: https://forms.abyz-lab.work"
echo ""
echo "Note: Local access (http://localhost/forms) is not configured."
echo "      Only external access via Cloudflare Tunnel is available."
echo ""
