##!/bin/bash
# To run this script, install Git Bash, available at https://gitforwindows.org/

set -e

# Set USER_HOME and create Code directory
echo "+++++++++++++++++++++++++++++++++++"
echo "Checking for and/or creating Code directory."
USER_HOME="$HOME"
CODE_DIR="$USER_HOME/Code"
mkdir -p "$CODE_DIR"

echo "Code directory created at: $CODE_DIR"

# Download DBeaver if not already present
echo "+++++++++++++++++++++++++++++++++++"
echo "Checking for DBeaver."
if [ ! -d "$USERPROFILE/AppData/Local/DBeaver" ] && [ ! -d "/c/Program Files/DBeaver" ]; then
    echo "DBeaver not found, downloading..."
    curl -L -o "$CODE_DIR/dbeaver_installer.exe" https://dbeaver.io/files/dbeaver-ce-latest-x86_64-setup.exe
    echo "Please run the installer manually: $CODE_DIR/dbeaver_installer.exe"
else
    echo "DBeaver already installed."
fi

# Install OpenJDK 17 if not already present
echo "+++++++++++++++++++++++++++++++++++"
echo "Checking for OpenJDK 17."
JDK_DIR="$CODE_DIR/jdk-17.0.15+6"
if [ ! -d "$JDK_DIR" ]; then
    echo "Downloading OpenJDK 17..."
    curl -L -o "$CODE_DIR/microsoft-jdk-17.0.15.zip" https://aka.ms/download-jdk/microsoft-jdk-17.0.15-windows-x64.zip
    unzip "$CODE_DIR/microsoft-jdk-17.0.15.zip" -d "$CODE_DIR"
    echo "OpenJDK 17 extracted to: $JDK_DIR"
else
    echo "OpenJDK 17 already installed."
fi

# Download UCanAccess if not already present
echo "+++++++++++++++++++++++++++++++++++"
echo "Checking for UCanAccess."
UCAN_DIR="$CODE_DIR/UCanAccess-5.0.1.bin"
if [ ! -d "$UCAN_DIR" ]; then
    echo "Manually download UCanAccess from https://downloads.sourceforge.net/project/ucanaccess/UCanAccess-5.0.1/"
    echo "Unzip UCanAccess into your Code directory."
else
    echo "UCanAccess already installed."
fi

# Download VS Code if not already present
echo "+++++++++++++++++++++++++++++++++++"
echo "Checking for VS Code."
if ! command -v code &> /dev/null; then
    echo "Downloading VS Code..."
    curl -L -o "$CODE_DIR/VSCodeUserSetup.exe" https://update.code.visualstudio.com/latest/win32-x64-user/stable
    echo "Please run the installer manually: $CODE_DIR/VSCodeUserSetup.exe"
    echo "After install, launch with: code . from the westbond_353637f_automation directory."
else
    echo "VS Code already installed."
fi

# Download Python if not already present
echo "+++++++++++++++++++++++++++++++++++"
echo "Checking for Python."
PYTHON_VERSION=$(python --version 2>&1 | awk '{print $2}')
if [[ $PYTHON_VERSION == 3.9.* ]]; then
    echo "Python 3.9 already installed."
	if command -v pip &> /dev/null; then
		echo "Installing Python packages..."
		pip install jaydebeapi jpype1
	else
		echo "pip not found. Please ensure Python is installed and added to PATH."
	fi
else
    echo "Python 3.9 is NOT installed"
    echo "Downloading Python 3.9.13..."
    curl -L -o "$CODE_DIR/python-3.9.13-amd64.exe" https://www.python.org/ftp/python/3.9.13/python-3.9.13-amd64.exe
    echo "Run the installer as Administrator and check 'Add python.exe to PATH'"
    echo "After install, Python will be available as 'python'"
	echo "Once python is installed, run "pip install jaydebeapi jpype1" on the command line, or run this script again."

fi

