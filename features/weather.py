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

        # Sri Lankan weather data and locations
        self.sri_lanka_weather = {
            'western_province': {
                'major_cities': {
                    'colombo': {
                        'name': 'Colombo',
                        'coordinates': {'lat': 6.9271, 'lon': 79.8612},
                        'elevation': 1,
                        'climate': 'tropical_monsoon',
                        'rainy_seasons': ['May-September', 'October-November'],
                        'best_time': 'December-April',
                        'local_tips': [
                            'Carry an umbrella during monsoon season',
                            'Avoid outdoor activities during heavy rains',
                            'Best time for beach visits: December-April',
                            'Traffic gets worse during rains'
                        ]
                    },
                    'gampaha': {
                        'name': 'Gampaha',
                        'coordinates': {'lat': 7.0897, 'lon': 79.9995},
                        'elevation': 12,
                        'climate': 'tropical_monsoon',
                        'rainy_seasons': ['May-September', 'October-November'],
                        'best_time': 'December-April',
                        'local_tips': [
                            'Good for paddy cultivation areas',
                            'Rivers may flood during heavy rains',
                            'Best for nature walks in dry season'
                        ]
                    },
                    'kalutara': {
                        'name': 'Kalutara',
                        'coordinates': {'lat': 6.5854, 'lon': 79.9607},
                        'elevation': 5,
                        'climate': 'tropical_monsoon',
                        'rainy_seasons': ['May-September', 'October-November'],
                        'best_time': 'December-April',
                        'local_tips': [
                            'Famous for beaches and coconut cultivation',
                            'Best for beach activities in dry season',
                            'Watch out for sea erosion during monsoon'
                        ]
                    },
                    'negombo': {
                        'name': 'Negombo',
                        'coordinates': {'lat': 7.2095, 'lon': 79.8384},
                        'elevation': 2,
                        'climate': 'tropical_monsoon',
                        'rainy_seasons': ['May-September', 'October-November'],
                        'best_time': 'December-April',
                        'local_tips': [
                            'Famous fishing harbor - fresh seafood',
                            'Best for beach activities in dry season',
                            'Lagoon tours available year-round'
                        ]
                    }
                },
                'popular_villages': {
                    'moratuwa': {
                        'name': 'Moratuwa',
                        'coordinates': {'lat': 6.7735, 'lon': 79.8816},
                        'elevation': 3,
                        'climate': 'tropical_monsoon',
                        'local_tips': [
                            'Famous for furniture making',
                            'Good for traditional crafts',
                            'Best visited in dry season'
                        ]
                    },
                    'panadura': {
                        'name': 'Panadura',
                        'coordinates': {'lat': 6.7131, 'lon': 79.9026},
                        'elevation': 4,
                        'climate': 'tropical_monsoon',
                        'local_tips': [
                            'Famous for traditional medicine',
                            'Good for Ayurvedic treatments',
                            'Best in dry season for outdoor activities'
                        ]
                    },
                    'wattala': {
                        'name': 'Wattala',
                        'coordinates': {'lat': 6.9895, 'lon': 79.8833},
                        'elevation': 8,
                        'climate': 'tropical_monsoon',
                        'local_tips': [
                            'Good for vegetable cultivation',
                            'Rivers and canals for boat rides',
                            'Best in dry season'
                        ]
                    },
                    'seeduwa': {
                        'name': 'Seeduwa',
                        'coordinates': {'lat': 7.1204, 'lon': 79.8384},
                        'elevation': 15,
                        'climate': 'tropical_monsoon',
                        'local_tips': [
                            'Near Bandaranaike International Airport',
                            'Good for bird watching',
                            'Best in dry season for outdoor activities'
                        ]
                    },
                    'horana': {
                        'name': 'Horana',
                        'coordinates': {'lat': 6.7153, 'lon': 80.0626},
                        'elevation': 25,
                        'climate': 'tropical_monsoon',
                        'local_tips': [
                            'Famous for rubber plantations',
                            'Good for hiking in dry season',
                            'Traditional village life experience'
                        ]
                    },
                    'bandaragama': {
                        'name': 'Bandaragama',
                        'coordinates': {'lat': 6.7214, 'lon': 79.9885},
                        'elevation': 12,
                        'climate': 'tropical_monsoon',
                        'local_tips': [
                            'Good for paddy cultivation',
                            'Traditional farming methods',
                            'Best visited in harvest season'
                        ]
                    },
                    'kesbewa': {
                        'name': 'Kesbewa',
                        'coordinates': {'lat': 6.6958, 'lon': 79.9387},
                        'elevation': 8,
                        'climate': 'tropical_monsoon',
                        'local_tips': [
                            'Famous for traditional fishing',
                            'Good for seafood lovers',
                            'Best in dry season for beach activities'
                        ]
                    },
                    'maharagama': {
                        'name': 'Maharagama',
                        'coordinates': {'lat': 6.8480, 'lon': 79.9265},
                        'elevation': 15,
                        'climate': 'tropical_monsoon',
                        'local_tips': [
                            'Good for shopping and markets',
                            'Traditional food available',
                            'Best in dry season for outdoor activities'
                        ]
                    },
                    'dehiwala': {
                        'name': 'Dehiwala',
                        'coordinates': {'lat': 6.8567, 'lon': 79.8612},
                        'elevation': 5,
                        'climate': 'tropical_monsoon',
                        'local_tips': [
                            'Famous for Dehiwala Zoo',
                            'Good for family outings',
                            'Best in dry season'
                        ]
                    },
                    'mount_lavinia': {
                        'name': 'Mount Lavinia',
                        'coordinates': {'lat': 6.8397, 'lon': 79.8636},
                        'elevation': 3,
                        'climate': 'tropical_monsoon',
                        'local_tips': [
                            'Famous for Mount Lavinia Hotel',
                            'Beautiful beach area',
                            'Best for beach activities in dry season'
                        ]
                    }
                }
            },
            'weather_patterns': {
                'monsoon_seasons': {
                    'southwest_monsoon': {
                        'period': 'May-September',
                        'description': 'Yala monsoon brings heavy rains to western and southern regions',
                        'impact': 'Heavy rainfall, flooding, traffic delays',
                        'advice': 'Carry umbrella, avoid outdoor activities during heavy rains'
                    },
                    'northeast_monsoon': {
                        'period': 'October-November',
                        'description': 'Maha monsoon brings moderate rains',
                        'impact': 'Moderate rainfall, cooler temperatures',
                        'advice': 'Light rain gear, good for indoor activities'
                    }
                },
                'dry_season': {
                    'period': 'December-April',
                    'description': 'Best weather for outdoor activities',
                    'impact': 'Sunny days, low humidity, perfect for tourism',
                    'advice': 'Best time for beach visits, hiking, and outdoor activities'
                }
            },
            'cultural_weather_tips': {
                'festivals': {
                    'sinhala_tamil_new_year': {
                        'period': 'April',
                        'weather': 'Hot and dry',
                        'advice': 'Perfect for outdoor celebrations and games'
                    },
                    'vesak': {
                        'period': 'May',
                        'weather': 'Start of monsoon',
                        'advice': 'Carry umbrella for lantern viewing'
                    },
                    'poson': {
                        'period': 'June',
                        'weather': 'Monsoon season',
                        'advice': 'Indoor activities recommended'
                    },
                    'esala_perahera': {
                        'period': 'July-August',
                        'weather': 'Monsoon season',
                        'advice': 'Bring rain gear for processions'
                    }
                },
                'agricultural_seasons': {
                    'yala_season': {
                        'period': 'May-August',
                        'crops': 'Rice, vegetables',
                        'weather': 'Monsoon rains',
                        'advice': 'Good for visiting paddy fields'
                    },
                    'maha_season': {
                        'period': 'September-March',
                        'crops': 'Rice, fruits',
                        'weather': 'Mixed conditions',
                        'advice': 'Best for agricultural tourism'
                    }
                }
            },
            'local_weather_advice': {
                'rainy_days': [
                    'Carry a compact umbrella',
                    'Wear quick-dry clothing',
                    'Avoid white clothes (mud stains)',
                    'Use waterproof footwear',
                    'Plan indoor activities',
                    'Check traffic updates'
                ],
                'sunny_days': [
                    'Use high SPF sunscreen',
                    'Stay hydrated with coconut water',
                    'Wear light cotton clothes',
                    'Plan outdoor activities early morning or late afternoon',
                    'Visit beaches and parks',
                    'Enjoy fresh fruit from local vendors'
                ],
                'humid_days': [
                    'Stay in air-conditioned places',
                    'Drink plenty of water',
                    'Wear breathable fabrics',
                    'Avoid heavy physical activities',
                    'Use talcum powder',
                    'Take frequent showers'
                ]
            }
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

    def get_sri_lanka_weather(self, location: str = None) -> str:
        """Get Sri Lankan weather information with cultural context"""
        try:
            if not location:
                location = 'colombo'  # Default to Colombo
            
            location = location.lower().replace(' ', '_')
            
            # Check if location exists in our database
            if location in self.sri_lanka_weather['western_province']['major_cities']:
                city_data = self.sri_lanka_weather['western_province']['major_cities'][location]
                return self._format_sri_lanka_city_weather(city_data)
            elif location in self.sri_lanka_weather['western_province']['popular_villages']:
                village_data = self.sri_lanka_weather['western_province']['popular_villages'][location]
                return self._format_sri_lanka_village_weather(village_data)
            else:
                return self._get_sri_lanka_general_weather(location)
                
        except Exception as e:
            logger.error(f"Error getting Sri Lanka weather: {e}")
            return "❌ Sorry, I couldn't get weather information for that location."

    def _format_sri_lanka_city_weather(self, city_data: Dict) -> str:
        """Format weather information for Sri Lankan cities"""
        current_month = datetime.now().strftime('%B')
        
        weather_info = f"🌤️ **{city_data['name']} Weather Information**\n\n"
        weather_info += f"📍 **Location:** {city_data['name']}, Western Province\n"
        weather_info += f"🌡️ **Climate:** Tropical Monsoon\n"
        weather_info += f"🏔️ **Elevation:** {city_data['elevation']}m above sea level\n\n"
        
        # Current season advice
        if current_month in ['May', 'June', 'July', 'August', 'September']:
            weather_info += "🌧️ **Current Season:** Southwest Monsoon (Yala)\n"
            weather_info += "⚠️ **Weather:** Heavy rains, high humidity\n"
            weather_info += "💡 **Advice:** Carry umbrella, avoid outdoor activities during heavy rains\n\n"
        elif current_month in ['October', 'November']:
            weather_info += "🌦️ **Current Season:** Northeast Monsoon (Maha)\n"
            weather_info += "🌧️ **Weather:** Moderate rains, cooler temperatures\n"
            weather_info += "💡 **Advice:** Light rain gear, good for indoor activities\n\n"
        else:
            weather_info += "☀️ **Current Season:** Dry Season\n"
            weather_info += "🌞 **Weather:** Sunny days, low humidity\n"
            weather_info += "💡 **Advice:** Perfect for outdoor activities and tourism\n\n"
        
        # Local tips
        weather_info += "🎯 **Local Tips:**\n"
        for tip in city_data['local_tips']:
            weather_info += f"• {tip}\n"
        
        weather_info += f"\n📅 **Best Time to Visit:** {city_data['best_time']}\n"
        weather_info += f"🌧️ **Rainy Seasons:** {', '.join(city_data['rainy_seasons'])}\n"
        
        return weather_info

    def _format_sri_lanka_village_weather(self, village_data: Dict) -> str:
        """Format weather information for Sri Lankan villages"""
        current_month = datetime.now().strftime('%B')
        
        weather_info = f"🏘️ **{village_data['name']} Village Weather**\n\n"
        weather_info += f"📍 **Location:** {village_data['name']}, Western Province\n"
        weather_info += f"🌡️ **Climate:** Tropical Monsoon\n"
        weather_info += f"🏔️ **Elevation:** {village_data['elevation']}m above sea level\n\n"
        
        # Current season advice
        if current_month in ['May', 'June', 'July', 'August', 'September']:
            weather_info += "🌧️ **Current Season:** Southwest Monsoon (Yala)\n"
            weather_info += "⚠️ **Weather:** Heavy rains, flooding possible\n"
            weather_info += "💡 **Advice:** Check road conditions, carry rain gear\n\n"
        elif current_month in ['October', 'November']:
            weather_info += "🌦️ **Current Season:** Northeast Monsoon (Maha)\n"
            weather_info += "🌧️ **Weather:** Moderate rains, good for agriculture\n"
            weather_info += "💡 **Advice:** Good time to see traditional farming\n\n"
        else:
            weather_info += "☀️ **Current Season:** Dry Season\n"
            weather_info += "🌞 **Weather:** Perfect for village visits\n"
            weather_info += "💡 **Advice:** Best time for traditional activities\n\n"
        
        # Local tips
        weather_info += "🎯 **Village Highlights:**\n"
        for tip in village_data['local_tips']:
            weather_info += f"• {tip}\n"
        
        return weather_info

    def get_sri_lanka_monsoon_info(self) -> str:
        """Get detailed monsoon information for Sri Lanka"""
        monsoon_info = "🌧️ **Sri Lankan Monsoon Seasons**\n\n"
        
        monsoon_info += "**🌊 Southwest Monsoon (Yala)**\n"
        monsoon_info += f"📅 **Period:** {self.sri_lanka_weather['weather_patterns']['monsoon_seasons']['southwest_monsoon']['period']}\n"
        monsoon_info += f"📝 **Description:** {self.sri_lanka_weather['weather_patterns']['monsoon_seasons']['southwest_monsoon']['description']}\n"
        monsoon_info += f"⚠️ **Impact:** {self.sri_lanka_weather['weather_patterns']['monsoon_seasons']['southwest_monsoon']['impact']}\n"
        monsoon_info += f"💡 **Advice:** {self.sri_lanka_weather['weather_patterns']['monsoon_seasons']['southwest_monsoon']['advice']}\n\n"
        
        monsoon_info += "**🌦️ Northeast Monsoon (Maha)**\n"
        monsoon_info += f"📅 **Period:** {self.sri_lanka_weather['weather_patterns']['monsoon_seasons']['northeast_monsoon']['period']}\n"
        monsoon_info += f"📝 **Description:** {self.sri_lanka_weather['weather_patterns']['monsoon_seasons']['northeast_monsoon']['description']}\n"
        monsoon_info += f"⚠️ **Impact:** {self.sri_lanka_weather['weather_patterns']['monsoon_seasons']['northeast_monsoon']['impact']}\n"
        monsoon_info += f"💡 **Advice:** {self.sri_lanka_weather['weather_patterns']['monsoon_seasons']['northeast_monsoon']['advice']}\n\n"
        
        monsoon_info += "**☀️ Dry Season**\n"
        monsoon_info += f"📅 **Period:** {self.sri_lanka_weather['weather_patterns']['dry_season']['period']}\n"
        monsoon_info += f"📝 **Description:** {self.sri_lanka_weather['weather_patterns']['dry_season']['description']}\n"
        monsoon_info += f"⚠️ **Impact:** {self.sri_lanka_weather['weather_patterns']['dry_season']['impact']}\n"
        monsoon_info += f"💡 **Advice:** {self.sri_lanka_weather['weather_patterns']['dry_season']['advice']}\n"
        
        return monsoon_info

    def get_sri_lanka_festival_weather(self, festival: str = None) -> str:
        """Get weather information for Sri Lankan festivals"""
        if not festival:
            current_month = datetime.now().strftime('%B')
            festivals = []
            for fest, data in self.sri_lanka_weather['cultural_weather_tips']['festivals'].items():
                if current_month in data['period']:
                    festivals.append(fest)
            
            if festivals:
                festival = festivals[0]
            else:
                return "🎭 **No major festivals this month.**\n\nUse `/weather_festival <festival_name>` for specific festival weather info."
        
        festival = festival.lower().replace(' ', '_')
        
        if festival in self.sri_lanka_weather['cultural_weather_tips']['festivals']:
            fest_data = self.sri_lanka_weather['cultural_weather_tips']['festivals'][festival]
            
            festival_info = f"🎭 **{festival.replace('_', ' ').title()} Weather Guide**\n\n"
            festival_info += f"📅 **Period:** {fest_data['period']}\n"
            festival_info += f"🌤️ **Weather:** {fest_data['weather']}\n"
            festival_info += f"💡 **Advice:** {fest_data['advice']}\n\n"
            
            # Add cultural context
            if festival == 'sinhala_tamil_new_year':
                festival_info += "🎊 **Cultural Context:** Traditional games, family gatherings, and outdoor celebrations are common.\n"
            elif festival == 'vesak':
                festival_info += "🕯️ **Cultural Context:** Lantern displays, temple visits, and spiritual activities.\n"
            elif festival == 'poson':
                festival_info += "🌙 **Cultural Context:** Religious processions and temple ceremonies.\n"
            elif festival == 'esala_perahera':
                festival_info += "🐘 **Cultural Context:** Grand processions with elephants, dancers, and traditional music.\n"
            
            return festival_info
        else:
            return "❌ Festival not found. Available festivals: Sinhala Tamil New Year, Vesak, Poson, Esala Perahera"

    def get_sri_lanka_agricultural_weather(self) -> str:
        """Get agricultural weather information for Sri Lanka"""
        current_month = datetime.now().strftime('%B')
        
        agri_info = "🌾 **Sri Lankan Agricultural Seasons**\n\n"
        
        # Determine current agricultural season
        if current_month in ['May', 'June', 'July', 'August']:
            season_data = self.sri_lanka_weather['cultural_weather_tips']['agricultural_seasons']['yala_season']
            agri_info += "🌱 **Current Season:** Yala Season\n"
        else:
            season_data = self.sri_lanka_weather['cultural_weather_tips']['agricultural_seasons']['maha_season']
            agri_info += "🌾 **Current Season:** Maha Season\n"
        
        agri_info += f"📅 **Period:** {season_data['period']}\n"
        agri_info += f"🌾 **Crops:** {season_data['crops']}\n"
        agri_info += f"🌤️ **Weather:** {season_data['weather']}\n"
        agri_info += f"💡 **Advice:** {season_data['advice']}\n\n"
        
        agri_info += "**🌾 Yala Season (May-August)**\n"
        yala_data = self.sri_lanka_weather['cultural_weather_tips']['agricultural_seasons']['yala_season']
        agri_info += f"📅 **Period:** {yala_data['period']}\n"
        agri_info += f"🌾 **Crops:** {yala_data['crops']}\n"
        agri_info += f"🌤️ **Weather:** {yala_data['weather']}\n"
        agri_info += f"💡 **Advice:** {yala_data['advice']}\n\n"
        
        agri_info += "**🌾 Maha Season (September-March)**\n"
        maha_data = self.sri_lanka_weather['cultural_weather_tips']['agricultural_seasons']['maha_season']
        agri_info += f"📅 **Period:** {maha_data['period']}\n"
        agri_info += f"🌾 **Crops:** {maha_data['crops']}\n"
        agri_info += f"🌤️ **Weather:** {maha_data['weather']}\n"
        agri_info += f"💡 **Advice:** {maha_data['advice']}\n"
        
        return agri_info

    def get_sri_lanka_weather_tips(self, weather_type: str = None) -> str:
        """Get weather-specific tips for Sri Lanka"""
        if not weather_type:
            current_month = datetime.now().strftime('%B')
            if current_month in ['May', 'June', 'July', 'August', 'September']:
                weather_type = 'rainy_days'
            elif current_month in ['December', 'January', 'February', 'March', 'April']:
                weather_type = 'sunny_days'
            else:
                weather_type = 'humid_days'
        
        weather_type = weather_type.lower().replace(' ', '_')
        
        if weather_type in self.sri_lanka_weather['local_weather_advice']:
            tips = self.sri_lanka_weather['local_weather_advice'][weather_type]
            
            if weather_type == 'rainy_days':
                title = "🌧️ **Rainy Day Tips for Sri Lanka**"
                emoji = "☔"
            elif weather_type == 'sunny_days':
                title = "☀️ **Sunny Day Tips for Sri Lanka**"
                emoji = "🌞"
            else:
                title = "💧 **Humid Day Tips for Sri Lanka**"
                emoji = "💦"
            
            tips_info = f"{title}\n\n"
            for tip in tips:
                tips_info += f"{emoji} {tip}\n"
            
            return tips_info
        else:
            return "❌ Weather type not found. Available types: rainy_days, sunny_days, humid_days"

    def get_sri_lanka_cities_list(self) -> str:
        """Get list of available Sri Lankan cities and villages"""
        cities_info = "🏙️ **Western Province Cities & Villages**\n\n"
        
        cities_info += "**🏙️ Major Cities:**\n"
        for city_key, city_data in self.sri_lanka_weather['western_province']['major_cities'].items():
            cities_info += f"• {city_data['name']} - {city_data['local_tips'][0]}\n"
        
        cities_info += "\n**🏘️ Popular Villages:**\n"
        for village_key, village_data in self.sri_lanka_weather['western_province']['popular_villages'].items():
            cities_info += f"• {village_data['name']} - {village_data['local_tips'][0]}\n"
        
        cities_info += "\n💡 **Usage:** `/weather_srilanka <city_or_village_name>`"
        
        return cities_info

    def _get_sri_lanka_general_weather(self, location: str) -> str:
        """Get general weather information for Sri Lanka"""
        general_info = f"🌤️ **Weather Information for {location.title()}**\n\n"
        general_info += "📍 **Location:** Western Province, Sri Lanka\n"
        general_info += "🌡️ **Climate:** Tropical Monsoon\n\n"
        
        current_month = datetime.now().strftime('%B')
        
        if current_month in ['May', 'June', 'July', 'August', 'September']:
            general_info += "🌧️ **Current Season:** Southwest Monsoon (Yala)\n"
            general_info += "⚠️ **Weather:** Heavy rains, high humidity\n"
            general_info += "💡 **Advice:** Carry umbrella, avoid outdoor activities during heavy rains\n"
        elif current_month in ['October', 'November']:
            general_info += "🌦️ **Current Season:** Northeast Monsoon (Maha)\n"
            general_info += "🌧️ **Weather:** Moderate rains, cooler temperatures\n"
            general_info += "💡 **Advice:** Light rain gear, good for indoor activities\n"
        else:
            general_info += "☀️ **Current Season:** Dry Season\n"
            general_info += "🌞 **Weather:** Sunny days, low humidity\n"
            general_info += "💡 **Advice:** Perfect for outdoor activities and tourism\n"
        
        general_info += "\n💡 **Try:** `/weather_srilanka_cities` for specific locations"
        
        return general_info
