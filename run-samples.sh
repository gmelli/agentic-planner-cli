#!/bin/bash

# Agentic Planner CLI - Sample Demonstrations
# Run this script to see all examples with clear separation

echo "========================================================================"
echo "AGENTIC PLANNER CLI - SAMPLE DEMONSTRATIONS"
echo "========================================================================"
echo

failed=0

# Say how the sample that just ran ended, and count the failures
report() {
    if [ "$1" -eq 0 ]; then
        echo "✓ COMPLETED"
    else
        echo "✗ FAILED (exit code $1)"
        failed=$((failed + 1))
    fi
}

# Helper function to run with clear separation
run_sample() {
    echo "▶ RUNNING: $1"
    echo "------------------------------------------------------------------------"
    eval "$1"
    local status=$?
    echo
    echo "------------------------------------------------------------------------"
    report $status
    echo
    read -p "Press Enter to continue to next sample..."
    echo
}

# Sample 1: Basic conversational query
run_sample 'docker run --rm agentic-planner-cli "explain quantum computing to me"'

# Sample 2: Educational request
run_sample 'docker run --rm agentic-planner-cli "help me understand machine learning"'

# Sample 3: Knowledge request
run_sample 'docker run --rm agentic-planner-cli "what should I know about blockchain"'

# Sample 4: Explain mode showing AI reasoning
echo "▶ RUNNING: docker run --rm agentic-planner-cli \"teach me about neural networks\" --explain"
echo "   (This shows how the AI decomposes your goal into steps)"
echo "------------------------------------------------------------------------"
docker run --rm agentic-planner-cli "teach me about neural networks" --explain
status=$?
echo
echo "------------------------------------------------------------------------"
report $status
echo
read -p "Press Enter to continue to next sample..."
echo

# Sample 5: Lite model profile
echo "▶ RUNNING: docker run --rm agentic-planner-cli \"what should I know about blockchain\" --model-profile lite"
echo "   (The profile option; both profiles run the same models)"
echo "------------------------------------------------------------------------"
docker run --rm agentic-planner-cli "what should I know about blockchain" --model-profile lite
status=$?
echo
echo "------------------------------------------------------------------------"
report $status
echo

echo "========================================================================"
if [ "$failed" -gt 0 ]; then
    echo "$failed OF 5 SAMPLES FAILED"
    echo "========================================================================"
    exit 1
fi
echo "ALL SAMPLES COMPLETED"
echo "========================================================================"
echo "Key features demonstrated:"
echo "• Conversational goal input"
echo "• Automatic goal decomposition"
echo "• Web search and summarization"
echo "• AI reasoning visibility (--explain)"
echo "========================================================================"