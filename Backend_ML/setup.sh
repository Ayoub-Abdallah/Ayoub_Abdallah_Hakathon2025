#!/bin/bash
# Setup script for Fake News Detection Project

echo "=========================================="
echo "Fake News Detection - Setup Script"
echo "=========================================="
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo -e "${GREEN}✓${NC} Python version: $python_version"
echo ""

# Create virtual environment
echo "Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "${GREEN}✓${NC} Virtual environment created"
else
    echo -e "${YELLOW}!${NC} Virtual environment already exists"
fi
echo ""

# Activate virtual environment
echo "To activate the virtual environment, run:"
echo -e "${YELLOW}source venv/bin/activate${NC}"
echo ""

# Install dependencies
echo "Would you like to install dependencies now? (y/n)"
read -r response
if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
    echo "Installing dependencies..."
    source venv/bin/activate
    pip install --upgrade pip
    pip install -r requirements.txt
    echo -e "${GREEN}✓${NC} Dependencies installed"
    
    # Download NLTK data
    echo ""
    echo "Downloading NLTK data..."
    python3 -c "import nltk; nltk.download('stopwords'); nltk.download('punkt')"
    echo -e "${GREEN}✓${NC} NLTK data downloaded"
fi
echo ""

# Check dataset directory
echo "Checking dataset directory..."
if [ -d "dataset" ]; then
    if [ -f "dataset/true.csv" ] && [ -f "dataset/fake.csv" ]; then
        echo -e "${GREEN}✓${NC} Dataset files found!"
    else
        echo -e "${RED}✗${NC} Dataset files missing!"
        echo "Please place 'true.csv' and 'fake.csv' in the dataset/ directory"
    fi
else
    echo -e "${RED}✗${NC} Dataset directory not found!"
fi
echo ""

# Display project structure
echo "Project Structure:"
echo "===================="
tree -L 2 -I 'venv|__pycache__|*.pyc|.git' 2>/dev/null || find . -maxdepth 2 -not -path '*/venv/*' -not -path '*/__pycache__/*' -not -path '*/.git/*' | head -30
echo ""

# Next steps
echo "=========================================="
echo "Next Steps:"
echo "=========================================="
echo ""
echo "1. Activate virtual environment:"
echo -e "   ${YELLOW}source venv/bin/activate${NC}"
echo ""
echo "2. Place your dataset files in dataset/:"
echo "   - dataset/true.csv"
echo "   - dataset/fake.csv"
echo ""
echo "3. Run the notebooks in order:"
echo "   - 01_eda.ipynb (Exploratory Data Analysis)"
echo "   - 02_eda_swot_imbalance.ipynb (SWOT & Imbalance)"
echo "   - 03_preprocessing_and_features.ipynb (Feature Engineering)"
echo "   - 04_classical_models_training.ipynb (Model Training)"
echo "   - 05_model_evaluation_and_explainability.ipynb (Evaluation)"
echo "   - 06_model_deployment_and_report.ipynb (Deployment)"
echo ""
echo "4. Launch Jupyter:"
echo -e "   ${YELLOW}jupyter notebook${NC}"
echo ""
echo "5. Or launch the web app:"
echo -e "   ${YELLOW}streamlit run app/app.py${NC}"
echo ""
echo "=========================================="
echo "For more information, see README.md"
echo "=========================================="
