#!/usr/bin/env python3
"""
Weather Feature
Provides weather information and forecasts
"""

import asyncio
import random
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import json

logger = logging.getLogger(__name__)

class WeatherManager:
    def __init__(self):
        self.user_locations = {}
        self.weather_cache = {}
        self.weather_alerts = {}
        
        # Weather conditions and emojis
        self.weather_conditions = {
            'clear': {
                'day': '☀️',
                'night': '🌙',
                'description': 'Clear sky'
            },
            'cloudy': {
                'day': '☁️',
                'night': '☁️',
                'description': 'Cloudy'
            },
            'partly_cloudy': {
                'day': '⛅',
                'night': '☁️',
                'description': 'Partly cloudy'
            },
            'rainy': {
                'day': '🌧️',
                'night': '🌧️',
                'description': 'Rainy'
            },
            'stormy': {
                'day': '⛈️',
                'night': '⛈️',
                'description': 'Stormy'
            },
            'snowy': {
                'day': '❄️',
                'night': '❄️',
                'description': 'Snowy'
            },
            'foggy': {
                'day': '🌫️',
                'night': '🌫️',
                'description': 'Foggy'
            },
            'windy': {
                'day': '💨',
                'night': '💨',
                'description': 'Windy'
            }
        }
        
        # Temperature ranges and descriptions
        self.temperature_ranges = {
            'freezing': {'min': -50, 'max': 0, 'emoji': '🥶', 'description': 'Freezing'},
            'cold': {'min': 0, 'max': 10, 'emoji': '❄️', 'description': 'Cold'},
            'cool': {'min': 10, 'max': 20, 'emoji': '🍃', 'description': 'Cool'},
            'mild': {'min': 20, 'max': 25, 'emoji': '🌤️', 'description': 'Mild'},
            'warm': {'min': 25, 'max': 30, 'emoji': '☀️', 'description': 'Warm'},
            'hot': {'min': 30, 'max': 40, 'emoji': '🔥', 'description': 'Hot'},
            'scorching': {'min': 40, 'max': 50, 'emoji': '🌡️', 'description': 'Scorching'}
        }
        
        # Sample cities for demo
        self.sample_cities = {
            'new york': {'lat': 40.7128, 'lon': -74.0060, 'country': 'USA'},
            'london': {'lat': 51.5074, 'lon': -0.1278, 'country': 'UK'},
            'tokyo': {'lat': 35.6762, 'lon': 139.6503, 'country': 'Japan'},
            'paris': {'lat': 48.8566, 'lon': 2.3522, 'country': 'France'},
            'sydney': {'lat': -33.8688, 'lon': 151.2093, 'country': 'Australia'},
            'mumbai': {'lat': 19.0760, 'lon': 72.8777, 'country': 'India'},
            'beijing': {'lat': 39.9042, 'lon': 116.4074, 'country': 'China'},
            'moscow': {'lat': 55.7558, 'lon': 37.6176, 'country': 'Russia'},
            'cairo': {'lat': 30.0444, 'lon': 31.2357, 'country': 'Egypt'},
            'rio de janeiro': {'lat': -22.9068, 'lon': -43.1729, 'country': 'Brazil'}
        }

    def get_temperature_description(self, temp: float) -> Dict:
        """Get temperature description and emoji"""
        for range_name, range_data in self.temperature_ranges.items():
            if range_data['min'] <= temp <= range_data['max']:
                return range_data
        return self.temperature_ranges['mild']  # Default

    def get_weather_condition(self, condition: str, is_day: bool = True) -> Dict:
        """Get weather condition emoji and description"""
        if condition in self.weather_conditions:
            condition_data = self.weather_conditions[condition]
            return {
                'emoji': condition_data['day'] if is_day else condition_data['night'],
                'description': condition_data['description']
            }
        return self.weather_conditions['clear']  # Default

    def generate_weather_data(self, location: str, is_day: bool = True) -> Dict:
        """Generate realistic weather data for a location"""
        # Simulate different weather patterns based on location
        location_lower = location.lower()
        
        # Seasonal adjustments
        current_month = datetime.now().month
        is_winter = current_month in [12, 1, 2]
        is_summer = current_month in [6, 7, 8]
        
        # Base temperature based on location
        if 'moscow' in location_lower or 'russia' in location_lower:
            base_temp = random.randint(-10, 15) if is_winter else random.randint(15, 30)
        elif 'sydney' in location_lower or 'australia' in location_lower:
            base_temp = random.randint(15, 25) if is_winter else random.randint(25, 35)
        elif 'cairo' in location_lower or 'egypt' in location_lower:
            base_temp = random.randint(15, 30) if is_winter else random.randint(30, 40)
        else:
            base_temp = random.randint(5, 25) if is_winter else random.randint(20, 35)
        
        # Add some randomness
        temp = base_temp + random.randint(-5, 5)
        
        # Determine weather condition based on temperature and season
        if temp < 0:
            condition = 'snowy'
        elif temp < 10:
            condition = random.choice(['rainy', 'cloudy', 'foggy'])
        elif temp < 20:
            condition = random.choice(['partly_cloudy', 'cloudy', 'clear'])
        elif temp < 30:
            condition = random.choice(['clear', 'partly_cloudy', 'windy'])
        else:
            condition = random.choice(['clear', 'windy'])
        
        # Get condition data
        condition_data = self.get_weather_condition(condition, is_day)
        temp_data = self.get_temperature_description(temp)
        
        # Generate additional data
        humidity = random.randint(30, 90)
        wind_speed = random.randint(0, 30)
        pressure = random.randint(1000, 1030)
        
        return {
            'location': location,
            'temperature': temp,
            'condition': condition,
            'condition_emoji': condition_data['emoji'],
            'condition_description': condition_data['description'],
            'temp_emoji': temp_data['emoji'],
            'temp_description': temp_data['description'],
            'humidity': humidity,
            'wind_speed': wind_speed,
            'pressure': pressure,
            'feels_like': temp + random.randint(-3, 3),
            'visibility': random.randint(5, 15),
            'uv_index': random.randint(1, 10),
            'timestamp': datetime.now()
        }

    def generate_forecast(self, location: str, days: int = 5) -> List[Dict]:
        """Generate weather forecast for multiple days"""
        forecast = []
        
        for day in range(days):
            date = datetime.now() + timedelta(days=day)
            is_weekend = date.weekday() >= 5
            
            # Adjust weather based on day of week (weekends might be different)
            if is_weekend:
                # Slightly better weather on weekends
                temp_adjustment = random.randint(0, 3)
            else:
                temp_adjustment = random.randint(-2, 2)
            
            weather_data = self.generate_weather_data(location)
            weather_data['temperature'] += temp_adjustment
            weather_data['date'] = date.strftime('%Y-%m-%d')
            weather_data['day_name'] = date.strftime('%A')
            
            forecast.append(weather_data)
        
        return forecast

    async def get_current_weather(self, location: str, user_id: int = None) -> str:
        """Get current weather for a location"""
        try:
            # Generate weather data
            weather_data = self.generate_weather_data(location)
            
            # Cache the data
            cache_key = f"{location.lower()}_{datetime.now().strftime('%Y%m%d_%H')}"
            self.weather_cache[cache_key] = weather_data
            
            # Store user location if provided
            if user_id:
                self.user_locations[user_id] = location
            
            # Format response
            response = f"""
🌤️ **Current Weather - {location.title()}**

{weather_data['condition_emoji']} **Condition:** {weather_data['condition_description']}
{weather_data['temp_emoji']} **Temperature:** {weather_data['temperature']}°C
🌡️ **Feels Like:** {weather_data['feels_like']}°C
💧 **Humidity:** {weather_data['humidity']}%
💨 **Wind Speed:** {weather_data['wind_speed']} km/h
📊 **Pressure:** {weather_data['pressure']} hPa
👁️ **Visibility:** {weather_data['visibility']} km
☀️ **UV Index:** {weather_data['uv_index']}/10

🕐 **Updated:** {weather_data['timestamp'].strftime('%H:%M')}
            """
            
            return response.strip()
            
        except Exception as e:
            logger.error(f"Error getting weather for {location}: {e}")
            return f"❌ Error getting weather for {location}. Please try again."

    async def get_weather_forecast(self, location: str, days: int = 5) -> str:
        """Get weather forecast for a location"""
        try:
            if days < 1 or days > 7:
                return "❌ Please specify 1-7 days for forecast."
            
            # Generate forecast
            forecast_data = self.generate_forecast(location, days)
            
            # Format response
            response = f"📅 **{days}-Day Forecast - {location.title()}**\n\n"
            
            for day_data in forecast_data:
                day_name = day_data['day_name']
                date = day_data['date']
                temp = day_data['temperature']
                condition_emoji = day_data['condition_emoji']
                condition_desc = day_data['condition_description']
                
                response += f"**{day_name} ({date})**\n"
                response += f"{condition_emoji} {condition_desc} | {temp}°C\n\n"
            
            return response.strip()
            
        except Exception as e:
            logger.error(f"Error getting forecast for {location}: {e}")
            return f"❌ Error getting forecast for {location}. Please try again."

    async def set_user_location(self, user_id: int, location: str) -> str:
        """Set user's default location"""
        try:
            # Validate location (check if it's in our sample cities or looks reasonable)
            location_lower = location.lower()
            
            if location_lower in self.sample_cities:
                self.user_locations[user_id] = location
                return f"✅ Location set to {location.title()}"
            else:
                # For demo purposes, accept any location
                self.user_locations[user_id] = location
                return f"✅ Location set to {location.title()}\n\n💡 **Note:** This is a demo system. Real weather data would require API integration."
            
        except Exception as e:
            logger.error(f"Error setting location for user {user_id}: {e}")
            return "❌ Error setting location. Please try again."

    async def get_user_weather(self, user_id: int) -> str:
        """Get weather for user's default location"""
        if user_id not in self.user_locations:
            return "❌ No default location set. Use /weather_set <location> to set your location."
        
        location = self.user_locations[user_id]
        return await self.get_current_weather(location, user_id)

    async def get_weather_alerts(self, location: str) -> str:
        """Get weather alerts for a location"""
        try:
            # Simulate weather alerts
            alerts = []
            
            # Generate random alerts based on weather conditions
            weather_data = self.generate_weather_data(location)
            
            if weather_data['temperature'] > 35:
                alerts.append({
                    'type': 'Heat Warning',
                    'emoji': '🔥',
                    'description': 'Extreme heat conditions expected'
                })
            
            if weather_data['wind_speed'] > 25:
                alerts.append({
                    'type': 'Wind Warning',
                    'emoji': '💨',
                    'description': 'Strong winds expected'
                })
            
            if weather_data['condition'] == 'stormy':
                alerts.append({
                    'type': 'Storm Warning',
                    'emoji': '⛈️',
                    'description': 'Severe storm conditions'
                })
            
            if weather_data['condition'] == 'snowy':
                alerts.append({
                    'type': 'Snow Warning',
                    'emoji': '❄️',
                    'description': 'Heavy snowfall expected'
                })
            
            if not alerts:
                return f"✅ **No Weather Alerts**\n\nNo active weather alerts for {location.title()}"
            
            # Format alerts
            response = f"⚠️ **Weather Alerts - {location.title()}**\n\n"
            
            for alert in alerts:
                response += f"{alert['emoji']} **{alert['type']}**\n{alert['description']}\n\n"
            
            return response.strip()
            
        except Exception as e:
            logger.error(f"Error getting weather alerts for {location}: {e}")
            return f"❌ Error getting weather alerts for {location}. Please try again."

    def get_weather_tips(self, weather_data: Dict) -> List[str]:
        """Get weather-related tips based on conditions"""
        tips = []
        temp = weather_data['temperature']
        condition = weather_data['condition']
        
        if temp < 0:
            tips.extend([
                "🧤 Dress warmly with multiple layers",
                "🧥 Wear a heavy coat and warm accessories",
                "👢 Use insulated footwear",
                "🚗 Check your car's antifreeze levels"
            ])
        elif temp < 10:
            tips.extend([
                "🧥 Wear a jacket or coat",
                "👖 Long pants recommended",
                "☔ Bring an umbrella if rain is expected",
                "🚶‍♂️ Consider indoor activities"
            ])
        elif temp < 20:
            tips.extend([
                "👕 Light jacket or sweater recommended",
                "🌤️ Good weather for outdoor activities",
                "🚶‍♂️ Perfect for walking or hiking",
                "📸 Great for photography"
            ])
        elif temp < 30:
            tips.extend([
                "👕 Light clothing recommended",
                "🧴 Don't forget sunscreen",
                "💧 Stay hydrated",
                "🏊‍♂️ Great weather for swimming"
            ])
        else:
            tips.extend([
                "🥵 Stay in air-conditioned areas",
                "💧 Drink plenty of water",
                "🧴 Use high SPF sunscreen",
                "⏰ Avoid outdoor activities during peak hours"
            ])
        
        if condition == 'rainy':
            tips.extend([
                "☔ Don't forget your umbrella",
                "👢 Wear waterproof shoes",
                "🚗 Drive carefully on wet roads",
                "🏠 Consider indoor activities"
            ])
        elif condition == 'stormy':
            tips.extend([
                "⚡ Stay indoors during storms",
                "🔌 Unplug electronic devices",
                "📱 Keep your phone charged",
                "🏠 Have emergency supplies ready"
            ])
        elif condition == 'windy':
            tips.extend([
                "🎩 Secure loose items",
                "🌳 Be aware of falling branches",
                "🚗 Drive carefully in windy conditions",
                "🏠 Close windows and doors"
            ])
        
        return tips[:4]  # Return top 4 tips

    async def get_weather_with_tips(self, location: str) -> str:
        """Get weather with helpful tips"""
        try:
            # Get weather data
            weather_data = self.generate_weather_data(location)
            
            # Get tips
            tips = self.get_weather_tips(weather_data)
            
            # Format response
            response = await self.get_current_weather(location)
            response += "\n\n💡 **Weather Tips:**\n"
            
            for tip in tips:
                response += f"• {tip}\n"
            
            return response
            
        except Exception as e:
            logger.error(f"Error getting weather with tips for {location}: {e}")
            return f"❌ Error getting weather for {location}. Please try again."

    def get_supported_cities(self) -> str:
        """Get list of supported cities"""
        cities = list(self.sample_cities.keys())
        cities.sort()
        
        response = "🌍 **Supported Cities:**\n\n"
        for city in cities:
            country = self.sample_cities[city]['country']
            response += f"• {city.title()}, {country}\n"
        
        response += "\n💡 **Note:** You can also try any other city name for demo purposes."
        return response

    async def get_weather_comparison(self, location1: str, location2: str) -> str:
        """Compare weather between two locations"""
        try:
            weather1 = self.generate_weather_data(location1)
            weather2 = self.generate_weather_data(location2)
            
            response = f"🌍 **Weather Comparison**\n\n"
            
            # Location 1
            response += f"📍 **{location1.title()}:**\n"
            response += f"{weather1['condition_emoji']} {weather1['temperature']}°C - {weather1['condition_description']}\n\n"
            
            # Location 2
            response += f"📍 **{location2.title()}:**\n"
            response += f"{weather2['condition_emoji']} {weather2['temperature']}°C - {weather2['condition_description']}\n\n"
            
            # Comparison
            temp_diff = weather1['temperature'] - weather2['temperature']
            if abs(temp_diff) < 2:
                comparison = "🌡️ **Temperature:** Similar temperatures"
            elif temp_diff > 0:
                comparison = f"🌡️ **Temperature:** {location1.title()} is {abs(temp_diff)}°C warmer"
            else:
                comparison = f"🌡️ **Temperature:** {location2.title()} is {abs(temp_diff)}°C warmer"
            
            response += comparison
            
            return response
            
        except Exception as e:
            logger.error(f"Error comparing weather: {e}")
            return "❌ Error comparing weather. Please try again."
