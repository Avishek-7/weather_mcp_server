#!/usr/bin/env python3
"""Test script for the weather MCP server"""
import asyncio
from weather import get_current_weather, get_forecast

async def test_weather_server():
    """Test the weather server functions directly"""
    
    # Test location: Patna, Bihar
    latitude = 25.5941
    longitude = 85.1376
    
    print("=" * 60)
    print("Testing Weather MCP Server")
    print("=" * 60)
    
    # Test current weather
    print("\n1. Testing get_current_weather()...")
    print("-" * 60)
    current = await get_current_weather(latitude, longitude)
    print(current)
    
    # Test forecast
    print("\n2. Testing get_forecast()...")
    print("-" * 60)
    forecast = await get_forecast(latitude, longitude, days=3)
    print(forecast)
    
    print("\n" + "=" * 60)
    print("Tests completed!")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(test_weather_server())
