#!/bin/bash

# This script now expects the JSON response from get-orders-summary to be piped into it.
response=$(cat)

# Parse JSON response directly from the root of the JSON object
totalOrders=$(echo "$response" | jq -r '.totalOrders // 0') # Use // 0 to handle null for count
totalRevenue=$(echo "$response" | jq -r '.totalRevenue // 0') # Use // 0 to handle null for sum
latestOrders=$(echo "$response" | jq -c '.orders // []') # Changed to 'orders' from 'recentOrders', handle null with empty array

output_message="📊 Laporan Hari Ini\n"

if [ "$totalOrders" -gt 0 ]; then
    # Format totalRevenue as Rupiah
    totalRevenueFormatted=$(printf "%.0f" "$totalRevenue" | sed -E ':a;s=([0-9]+)([0-9]{3})=\1.\2=;ta' | sed 's/^/Rp /')
    
    output_message+="- Total Order: $totalOrders\n"
    output_message+="- Total Revenue: $totalRevenueFormatted\n"

    # Get the count of latest orders
    numLatestOrders=$(echo "$latestOrders" | jq '. | length')

    if [ "$numLatestOrders" -gt 0 ]; then
        output_message+="\n📦 Top 3 Order Terbaru:\n"
        # Loop through the first 3 latest orders
        for i in $(seq 0 $(( (numLatestOrders > 3 ? 2 : numLatestOrders - 1) )) ); do
            customerName=$(echo "$latestOrders" | jq -r ".[$i].customerName")
            totalPrice=$(echo "$latestOrders" | jq -r ".[$i].totalPrice // 0")
            totalPriceFormatted=$(printf "%.0f" "$totalPrice" | sed -E ':a;s=([0-9]+)([0-9]{3})=\1.\2=;ta' | sed 's/^/Rp /')
            output_message+="- $customerName: $totalPriceFormatted\n"
        done
    fi
else
    output_message+="Belum ada order hari ini."
fi

# Echo the final message to stdout
echo "$output_message"
