#!/bin/bash
while ps aux | grep -q "[p]ython train_model.py"; do
    sleep 5
done
echo ""
echo "=========================================="
echo "TRAINING COMPLETED!"
echo "=========================================="
echo ""
if [ -f artifacts/best_model.pkl ]; then
    echo "✓ Model saved: artifacts/best_model.pkl"
    ls -lh artifacts/*.pkl 2>/dev/null
fi
if [ -f artifacts/training_results.csv ]; then
    echo ""
    echo "Training Results:"
    cat artifacts/training_results.csv
fi
