#!/bin/bash
# Monitor ultra-advanced training progress

echo "Monitoring ultra-advanced training..."
echo "Press Ctrl+C to stop monitoring (training will continue)"
echo ""

while ps aux | grep -q "[p]ython.*train_ultra"; do
    clear
    echo "═══════════════════════════════════════════════════════════════"
    echo "  ULTRA-ADVANCED TRAINING MONITOR"
    echo "═══════════════════════════════════════════════════════════════"
    echo ""
    
    # Show process info
    ps aux | grep "[p]ython.*train_ultra" | awk '{printf "  CPU: %s%% | Memory: %s%% | Runtime: %s\n", $3, $4, $10}'
    
    echo ""
    echo "  Latest Output:"
    echo "  ─────────────"
    tail -20 ultra_training.log 2>/dev/null | sed 's/^/  /'
    
    echo ""
    echo "═══════════════════════════════════════════════════════════════"
    
    sleep 10
done

echo ""
echo "═══════════════════════════════════════════════════════════════"
echo "  TRAINING COMPLETED!"
echo "═══════════════════════════════════════════════════════════════"
echo ""

if [ -f artifacts/ultra_results.csv ]; then
    echo "📊 Results:"
    cat artifacts/ultra_results.csv
    echo ""
fi

if [ -f ultra_training.log ]; then
    echo "🎯 Final Performance:"
    grep -A 10 "FINAL TEST SET PERFORMANCE" ultra_training.log || echo "Check ultra_training.log for details"
fi
