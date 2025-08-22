#!/usr/bin/env python3
"""
Psychological Warfare System
Advanced scare tactics with realistic hacker simulation and psychological manipulation
"""

import re
import random
import time
import asyncio
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import logging

logger = logging.getLogger(__name__)

class PsychologicalWarfare:
    def __init__(self):
        self.target_profiles = {}  # Track targets across sessions
        self.escalation_levels = {}  # Track escalation per user
        self.session_data = {}  # Store session-specific data
        self.terminated_users = set()  # Track permanently terminated users
        
        # Load terminated users from database on startup
        self._load_terminated_users()
        
        # Advanced behavioral tracking
        self.user_behavior_history = {}  # Track user behavior patterns
        self.threat_scores = {}  # Dynamic threat scoring
        self.ai_personality_mode = True  # AI voice personality
        self.offline_surveillance = {}  # Track offline intrusion attempts
        self.prank_profiles = {}  # Different prank sets per user type
        self.processing_times = {}  # Track processing times for realism
        
        # Initialize advanced features
        self._initialize_advanced_features()
        
        # Psychological profiles for different spam types
        self.spam_profiles = {
            'romance_scam': {
                'keywords': ['dear', 'love', 'romance', 'marriage', 'single', 'meet'],
                'scare_script': 'fbi_romance',
                'escalation': 'romance_escalation'
            },
            'crypto_scam': {
                'keywords': ['bitcoin', 'crypto', 'investment', 'profit', 'money', 'earn'],
                'scare_script': 'financial_crimes',
                'escalation': 'financial_escalation'
            },
            'pharma_scam': {
                'keywords': ['viagra', 'medicine', 'drug', 'pill', 'prescription'],
                'scare_script': 'health_authorities',
                'escalation': 'health_escalation'
            },
            'lottery_scam': {
                'keywords': ['lottery', 'winner', 'prize', 'jackpot', 'million'],
                'scare_script': 'fraud_detection',
                'escalation': 'fraud_escalation'
            },
            'general_spam': {
                'keywords': ['free', 'click', 'offer', 'limited', 'act now'],
                'scare_script': 'general_threat',
                'escalation': 'general_escalation'
            }
        }
        
        # Realistic technical jargon
        self.tech_jargon = {
            'network': [
                'TLS handshake established', 'Packet sniffing enabled', 'Port scanning initiated',
                'DNS resolution complete', 'ARP table updated', 'MAC address logged',
                'Network topology mapped', 'Traffic analysis active', 'Proxy detection enabled'
            ],
            'system': [
                'Root privilege escalation detected', 'Kernel module loaded', 'System call intercepted',
                'Memory dump initiated', 'Process tree mapped', 'Registry access granted',
                'File system traversal complete', 'Service enumeration active', 'Vulnerability scan running'
            ],
            'security': [
                'Firewall bypass detected', 'IDS evasion attempted', 'Encryption key extracted',
                'Certificate validation failed', 'Authentication bypass successful', 'Session hijacking detected',
                'Man-in-the-middle attack active', 'Zero-day exploit deployed', 'Backdoor installation complete'
            ],
            'forensics': [
                'Digital footprint analysis', 'Browser history extracted', 'Cache files recovered',
                'Temporary files preserved', 'Log files analyzed', 'Metadata extraction complete',
                'Timeline reconstruction active', 'Evidence preservation initiated', 'Chain of custody established'
            ]
        }
        
        # Fake authority systems
        self.authorities = {
            'fbi': {
                'name': 'Federal Bureau of Investigation',
                'division': 'Cyber Crime Division',
                'prefix': 'FBI-CYBER',
                'agents': ['Agent Smith', 'Agent Johnson', 'Agent Williams', 'Agent Brown', 'Agent Davis']
            },
            'telegram': {
                'name': 'Telegram Security Division',
                'division': 'Anti-Spam Task Force',
                'prefix': 'TG-SEC',
                'agents': ['Security Officer Alpha', 'Security Officer Beta', 'Security Officer Gamma']
            },
            'interpol': {
                'name': 'INTERPOL Cybercrime Unit',
                'division': 'Digital Forensics Division',
                'prefix': 'INT-CYBER',
                'agents': ['Detective Chen', 'Detective Rodriguez', 'Detective Patel']
            }
        }
        
        # Advanced simulation data
        self.fake_ports = [22, 80, 443, 8080, 3306, 5432, 27017, 6379, 9200, 11211]
        self.fake_devices = [
            'Samsung Galaxy S21', 'iPhone 13 Pro', 'HP Pavilion Laptop', 'MacBook Air M1',
            'Dell XPS 13', 'ASUS ROG Gaming Laptop', 'iPad Pro', 'Google Pixel 6',
            'OnePlus 9', 'Xiaomi Mi 11', 'Lenovo ThinkPad', 'Acer Swift 3'
        ]
        self.fake_ips = [
            '185.27.134.166', '192.168.1.45', '10.0.0.23', '172.16.0.89',
            '203.45.67.123', '98.76.54.32', '45.67.89.12', '156.78.90.34'
        ]
        
        # AI personality patterns
        self.ai_personality = {
            'prefix': '[SYSTEM]',
            'tone': 'cold_ai',
            'style': 'technical_authoritative',
            'response_patterns': [
                'Analysis complete. Threat level: {level}',
                'User behavior pattern detected: {pattern}',
                'Security protocol {protocol} activated',
                'Database cross-reference: {result}',
                'Encryption status: {status}'
            ]
        }
        
        # Threat level definitions
        self.threat_levels = {
            'low': {'score': 1, 'color': '🟢', 'action': 'monitor'},
            'medium': {'score': 3, 'color': '🟡', 'action': 'warn'},
            'high': {'score': 6, 'color': '🟠', 'action': 'threaten'},
            'critical': {'score': 9, 'color': '🔴', 'action': 'terminate'},
            'elevated': {'score': 5, 'color': '🟣', 'action': 'escalate'}
        }
        
        # Prank sequences for different user types
        self.prank_sequences = {
            'romance_scam': ['fake_scan', 'fake_virus', 'fake_ban'],
            'crypto_scam': ['fake_miner', 'fake_trace', 'fake_interpol'],
            'pharma_scam': ['fake_fda', 'fake_health_scan', 'fake_arrest'],
            'lottery_scam': ['fake_lottery_trace', 'fake_fraud_detection', 'fake_legal_action'],
            'general_spam': ['fake_scan', 'fake_network_map', 'fake_termination']
        }
        
        # Matrix/Glitch effects
        self.matrix_effects = [
            "01001000 01000001 01000011 01001011 01000101 01000100",
            "DEADBEEF CAFEBABE 1337C0DE F00DBAR",
            "ERROR: SPAM_DETECTED\nSTATUS: QUARANTINED\nACTION: TERMINATE",
            "ACCESS DENIED\nSECURITY LEVEL: MAXIMUM\nTHREAT: CONFIRMED",
            "FATAL ERROR: USER_BANNED\nCODE: 0xDEADBEEF"
        ]
        
        # Captcha hell sequences
        self.captcha_hell = [
            "Solve: 2x + 7 = 15",
            "What is the 15th digit of π?",
            "Decrypt: U2FsdGVkX1+",
            "Prove you're human: Click all images with traffic lights",
            "Complete: The quick brown fox ___ over the lazy dog"
        ]
        
        # Realistic device simulation
        self.device_simulation = {
            'contacts': lambda: random.randint(150, 500),
            'photos': lambda: random.randint(200, 1000),
            'messages': lambda: random.randint(1000, 5000),
            'apps': lambda: random.randint(20, 80),
            'storage_used': lambda: f"{random.randint(8, 64)}.{random.randint(0, 99)}GB",
            'battery': lambda: f"{random.randint(15, 85)}%",
            'signal': lambda: random.choice(['4G', '5G', 'WiFi']),
            'location': lambda: random.choice([
                'Western Province, Colombo Area', 'Greater London, UK', 'New York Metro Area',
                'Mumbai Region, India', 'Toronto Area, Canada', 'Sydney Metro, Australia'
            ])
        }

    def analyze_spam_profile(self, message_text: str) -> Dict:
        """Analyze message and determine psychological profile"""
        message_lower = message_text.lower()
        profile_scores = {}
        
        for profile_name, profile_data in self.spam_profiles.items():
            score = 0
            for keyword in profile_data['keywords']:
                if keyword in message_lower:
                    score += 1
            
            if score > 0:
                profile_scores[profile_name] = score
        
        if profile_scores:
            # Return the highest scoring profile
            best_profile = max(profile_scores.items(), key=lambda x: x[1])
            return {
                'profile': best_profile[0],
                'confidence': best_profile[1] / len(self.spam_profiles[best_profile[0]]['keywords']),
                'scare_script': self.spam_profiles[best_profile[0]]['scare_script'],
                'escalation': self.spam_profiles[best_profile[0]]['escalation']
            }
        
        return {
            'profile': 'general_spam',
            'confidence': 0.5,
            'scare_script': 'general_threat',
            'escalation': 'general_escalation'
        }

    def generate_case_id(self, authority: str = 'fbi') -> str:
        """Generate realistic case ID"""
        auth_data = self.authorities[authority]
        timestamp = datetime.now().strftime('%y%m%d')
        random_num = random.randint(1000, 9999)
        return f"{auth_data['prefix']}-{timestamp}-{random_num}"

    def get_escalation_level(self, user_id: int) -> int:
        """Get current escalation level for user"""
        return self.escalation_levels.get(user_id, 0)

    def increment_escalation(self, user_id: int) -> int:
        """Increment escalation level and return new level"""
        current = self.get_escalation_level(user_id)
        new_level = min(current + 1, 5)  # Max 5 levels
        self.escalation_levels[user_id] = new_level
        return new_level

    async def execute_psychological_attack(self, client, chat_id: int, user_id: int, message_text: str, username: str = None) -> None:
        """Execute a comprehensive psychological warfare attack with advanced features"""
        try:
            # Check if user is already terminated
            if self.is_user_terminated(user_id):
                await self._handle_terminated_user(client, chat_id, user_id)
                return
            
            # Update behavior history
            if user_id not in self.user_behavior_history:
                self.user_behavior_history[user_id] = []
            
            # Detect chat patterns and add to history
            patterns = self._detect_chat_patterns(message_text)
            self.user_behavior_history[user_id].extend(patterns)
            
            # Calculate threat score
            threat_data = self._calculate_threat_score(user_id, message_text)
            
            # Check for repeat offender
            is_repeat_offender = len(self.user_behavior_history[user_id]) > 1
            
            # Analyze the target
            profile = self.analyze_spam_profile(message_text)
            escalation_level = self.get_escalation_level(user_id)
            
            logger.info(f"Psychological attack on user {user_id}: {profile['profile']} (level {escalation_level}, threat: {threat_data['level']})")
            
            # AI personality greeting for repeat offenders
            if is_repeat_offender:
                personalization = self._get_user_personalization(user_id, username)
                ai_message = self._generate_ai_message(f"Welcome back. Last intrusion attempt: {datetime.now().strftime('%d-%b-%Y %H:%M')}. Repeat offenders are blacklisted permanently.", 'warning')
                await client.send_message(chat_id, f"{ai_message}\n{personalization}", parse_mode='markdown')
                await asyncio.sleep(2)
            
            # Threat level announcement
            threat_message = f"{threat_data['color']} **THREAT LEVEL: {threat_data['level'].upper()}**\n\n`Score: {threat_data['score']}/15`\n`Action: {threat_data['action'].upper()}`"
            await client.send_message(chat_id, threat_message, parse_mode='markdown')
            await asyncio.sleep(1)
            
            # Choose attack strategy based on escalation level
            if escalation_level == 0:
                await self._phase_1_initial_scan_advanced(client, chat_id, user_id, profile, threat_data)
            elif escalation_level == 1:
                await self._phase_2_deep_analysis_advanced(client, chat_id, user_id, profile, threat_data)
            elif escalation_level == 2:
                await self._phase_3_threat_assessment_advanced(client, chat_id, user_id, profile, threat_data)
            elif escalation_level == 3:
                await self._phase_4_authority_involvement_advanced(client, chat_id, user_id, profile, threat_data)
            elif escalation_level == 4:
                await self._phase_5_final_warning_advanced(client, chat_id, user_id, profile, threat_data)
            else:
                await self._phase_6_execution_advanced(client, chat_id, user_id, profile, threat_data)
            
            # Increment escalation for next time (only if not terminated)
            if not self.is_user_terminated(user_id):
                self.increment_escalation(user_id)
            
            # Add some randomness - occasionally trigger special attacks
            if random.random() < 0.3:  # 30% chance
                await self._trigger_random_special_attack(client, chat_id, user_id, profile)
            
        except Exception as e:
            logger.error(f"Error in psychological attack: {e}")

    async def _trigger_random_special_attack(self, client, chat_id: int, user_id: int, profile: Dict) -> None:
        """Trigger random special attacks for variety"""
        special_attacks = [
            self._fake_port_scan,
            self._fake_network_map,
            self._fake_ip_reporting,
            self._fake_bitcoin_miner,
            self._fake_encryption_warning,
            self._matrix_flood_attack,
            self._captcha_hell_attack,
            self._silent_treatment_mode,
            self._loop_reality_trick
        ]
        
        attack = random.choice(special_attacks)
        await attack(client, chat_id, user_id)

    async def _phase_1_initial_scan(self, client, chat_id: int, user_id: int, profile: Dict) -> None:
        """Phase 1: Initial system scan and detection"""
        await client.send_message(chat_id, "🔍 **SYSTEM SCAN INITIATED**\n\n`Analyzing message patterns...`", parse_mode='markdown')
        await asyncio.sleep(2)
        
        # Show scanning progress
        for i in range(1, 6):
            progress = "█" * i + "░" * (5 - i)
            tech_log = random.choice(self.tech_jargon['network'])
            await client.send_message(chat_id, f"`{tech_log}`\nProgress: [{progress}] {i*20}%", parse_mode='markdown')
            await asyncio.sleep(1.5)
        
        # Profile detection
        await client.send_message(chat_id, f"⚠️ **THREAT PROFILE DETECTED**\n\n`Category: {profile['profile'].replace('_', ' ').title()}`\n`Confidence: {profile['confidence']*100:.1f}%`\n`Risk Level: {'HIGH' if profile['confidence'] > 0.7 else 'MEDIUM'}`", parse_mode='markdown')

    async def _phase_1_initial_scan_advanced(self, client, chat_id: int, user_id: int, profile: Dict, threat_data: Dict) -> None:
        """Phase 1: Advanced initial system scan with processing times"""
        ai_message = self._generate_ai_message("Initializing system scan protocol...", 'info')
        await client.send_message(chat_id, f"{ai_message}\n\n`Analyzing message patterns...`", parse_mode='markdown')
        
        # Simulate processing time
        processing_time = await self._simulate_processing_time('scan')
        
        # Simulate scanning progress with AI personality
        for i in range(1, 6):
            progress = "█" * i + "░" * (5 - i)
            tech_log = random.choice(self.tech_jargon['network'])
            ai_progress = self._generate_ai_message(f"Scan progress: {i*20}% - {tech_log}")
            await client.send_message(chat_id, f"{ai_progress}\n`Progress: [{progress}] {i*20}%`", parse_mode='markdown')
            await asyncio.sleep(1.5)
        
        # Enhanced profile detection with threat score
        ai_detection = self._generate_ai_message(f"Threat profile detected: {profile['profile'].replace('_', ' ').title()}", 'warning')
        await client.send_message(chat_id, f"{ai_detection}\n\n`Category: {profile['profile'].replace('_', ' ').title()}`\n`Confidence: {profile['confidence']*100:.1f}%`\n`Threat Score: {threat_data['score']}/15`\n`Processing Time: {processing_time:.1f}s`", parse_mode='markdown')

    async def _phase_2_deep_analysis_advanced(self, client, chat_id: int, user_id: int, profile: Dict, threat_data: Dict) -> None:
        """Phase 2: Advanced deep analysis with device simulation and processing times"""
        ai_message = self._generate_ai_message("Initiating deep analysis protocol...", 'info')
        await client.send_message(chat_id, f"{ai_message}\n\n`Comprehensive system scan in progress...`", parse_mode='markdown')
        
        processing_time = await self._simulate_processing_time('analysis')
        
        # Enhanced device access simulation
        device_data = {
            'contacts': self.device_simulation['contacts'](),
            'photos': self.device_simulation['photos'](),
            'messages': self.device_simulation['messages'](),
            'storage': self.device_simulation['storage_used'](),
            'location': self.device_simulation['location']()
        }
        
        # AI personality device access messages
        access_messages = [
            f"{self._generate_ai_message('Device access granted')}\n\n`Contacts synced: {device_data['contacts']} entries`\n`Processing time: {processing_time:.1f}s`",
            f"{self._generate_ai_message('Media analysis complete')}\n\n`Gallery detected: {device_data['photos']} photos`\n`Storage used: {device_data['storage']}`",
            f"{self._generate_ai_message('Message logs extracted')}\n\n`Chat history: {device_data['messages']} messages`\n`Encryption: TLS 1.3 active`",
            f"{self._generate_ai_message('Location tracking active')}\n\n`GPS coordinates: {device_data['location']}`\n`Accuracy: ±5 meters`"
        ]
        
        for message in access_messages:
            await client.send_message(chat_id, message, parse_mode='markdown')
            await asyncio.sleep(2)

    async def _phase_3_threat_assessment_advanced(self, client, chat_id: int, user_id: int, profile: Dict, threat_data: Dict) -> None:
        """Phase 3: Advanced threat assessment with case tracking"""
        case_id = self.generate_case_id()
        
        ai_message = self._generate_ai_message(f"Threat assessment initiated - Case ID: {case_id}", 'warning')
        await client.send_message(chat_id, f"{ai_message}\n\n`Status: UNDER INVESTIGATION`\n`Threat Level: {threat_data['level'].upper()}`", parse_mode='markdown')
        
        processing_time = await self._simulate_processing_time('threat_assessment')
        
        # Enhanced evidence collection with AI personality
        evidence_messages = [
            f"{self._generate_ai_message('Evidence collection in progress')}\n\n`Digital footprint: ANALYZED`\n`Behavioral patterns: LOGGED`\n`Processing time: {processing_time:.1f}s`",
            f"{self._generate_ai_message('Forensic analysis complete')}\n\n`Browser history: EXTRACTED`\n`Cache files: PRESERVED`\n`Threat score: {threat_data['score']}/15`",
            f"{self._generate_ai_message('Threat metrics calculated')}\n\n`Risk score: {threat_data['score']}/15`\n`Threat level: {threat_data['level'].upper()}`\n`Action required: {threat_data['action'].upper()}`"
        ]
        
        for message in evidence_messages:
            await client.send_message(chat_id, message, parse_mode='markdown')
            await asyncio.sleep(2)

    async def _phase_4_authority_involvement_advanced(self, client, chat_id: int, user_id: int, profile: Dict, threat_data: Dict) -> None:
        """Phase 4: Advanced authority involvement with processing times"""
        authority = random.choice(list(self.authorities.keys()))
        auth_data = self.authorities[authority]
        agent = random.choice(auth_data['agents'])
        
        ai_message = self._generate_ai_message(f"Authority notification sent to {auth_data['name']}", 'warning')
        await client.send_message(chat_id, f"{ai_message}\n\n`{auth_data['division']}`\n`Agent: {agent}`\n`Threat Level: {threat_data['level'].upper()}`", parse_mode='markdown')
        
        processing_time = await self._simulate_processing_time('authority_contact')
        
        # Enhanced legal threats with AI personality
        legal_messages = [
            f"{self._generate_ai_message('Legal proceedings initiated')}\n\n`Case forwarded to {auth_data['name']}`\n`Criminal charges: PENDING`\n`Processing time: {processing_time:.1f}s`",
            f"{self._generate_ai_message('Final warning issued')}\n\n`Cease all activities immediately`\n`Further violations = Legal action`\n`Threat score: {threat_data['score']}/15`",
            f"{self._generate_ai_message('Response deadline set')}\n\n`You have 24 hours to respond`\n`Failure to comply = Arrest warrant`\n`Authority: {auth_data['name']}`"
        ]
        
        for message in legal_messages:
            await client.send_message(chat_id, message, parse_mode='markdown')
            await asyncio.sleep(3)

    async def _phase_5_final_warning_advanced(self, client, chat_id: int, user_id: int, profile: Dict, threat_data: Dict) -> None:
        """Phase 5: Advanced final warning with enhanced countdown"""
        ai_message = self._generate_ai_message("Account termination sequence initiated", 'error')
        await client.send_message(chat_id, f"{ai_message}\n\n`All data will be permanently deleted`\n`Threat Level: {threat_data['level'].upper()}`", parse_mode='markdown')
        
        processing_time = await self._simulate_processing_time('termination')
        
        # Enhanced countdown sequence with AI personality
        for i in range(10, 0, -1):
            ai_countdown = self._generate_ai_message(f"Countdown: {i} seconds remaining", 'warning')
            countdown_msg = f"{ai_countdown}\n\n`Account will be terminated in {i} seconds`\n`Appeal process: CLOSED`\n`Processing time: {processing_time:.1f}s`"
            await client.send_message(chat_id, countdown_msg, parse_mode='markdown')
            await asyncio.sleep(1)
        
        ai_terminated = self._generate_ai_message("Account terminated successfully", 'error')
        await client.send_message(chat_id, f"{ai_terminated}\n\n`All data has been permanently erased`\n`Access denied permanently`", parse_mode='markdown')
        
        # Execute termination
        await self._execute_termination(client, chat_id, user_id, profile)

    async def _phase_6_execution_advanced(self, client, chat_id: int, user_id: int, profile: Dict, threat_data: Dict) -> None:
        """Phase 6: Advanced execution with enhanced blacklist"""
        ai_message = self._generate_ai_message("Execution protocol completed", 'error')
        await client.send_message(chat_id, f"{ai_message}\n\n`User has been permanently blacklisted`\n`Global database updated`\n`Access revoked: PERMANENT`", parse_mode='markdown')
        
        processing_time = await self._simulate_processing_time('termination')
        
        # Enhanced blacklist notification with AI personality
        blacklist_id = f"BL-{random.randint(10000, 99999)}"
        ai_blacklist = self._generate_ai_message(f"Blacklist entry created: {blacklist_id}", 'error')
        await client.send_message(chat_id, f"{ai_blacklist}\n\n`Status: PERMANENT`\n`Reason: Multiple violations`\n`Appeal: NOT ALLOWED`\n`Processing time: {processing_time:.1f}s`", parse_mode='markdown')
        
        # Execute termination
        await self._execute_termination(client, chat_id, user_id, profile)

    async def _phase_2_deep_analysis(self, client, chat_id: int, user_id: int, profile: Dict) -> None:
        """Phase 2: Deep system analysis and device simulation"""
        await client.send_message(chat_id, "🔬 **DEEP ANALYSIS MODE**\n\n`Initiating comprehensive system scan...`", parse_mode='markdown')
        await asyncio.sleep(2)
        
        # Simulate device access
        device_data = {
            'contacts': self.device_simulation['contacts'](),
            'photos': self.device_simulation['photos'](),
            'messages': self.device_simulation['messages'](),
            'storage': self.device_simulation['storage_used'](),
            'location': self.device_simulation['location']()
        }
        
        access_messages = [
            f"📱 **DEVICE ACCESS GRANTED**\n\n`Contacts synced: {device_data['contacts']} entries`",
            f"📸 **MEDIA ANALYSIS**\n\n`Gallery detected: {device_data['photos']} photos`\n`Storage used: {device_data['storage']}`",
            f"💬 **MESSAGE LOGS**\n\n`Chat history: {device_data['messages']} messages`\n`Encryption: TLS 1.3 active`",
            f"📍 **LOCATION TRACKING**\n\n`GPS coordinates: {device_data['location']}`\n`Accuracy: ±5 meters`"
        ]
        
        for message in access_messages:
            await client.send_message(chat_id, message, parse_mode='markdown')
            await asyncio.sleep(2)

    async def _phase_3_threat_assessment(self, client, chat_id: int, user_id: int, profile: Dict) -> None:
        """Phase 3: Threat assessment and evidence collection"""
        case_id = self.generate_case_id()
        
        await client.send_message(chat_id, f"🚨 **THREAT ASSESSMENT**\n\n`Case ID: {case_id}`\n`Status: UNDER INVESTIGATION`", parse_mode='markdown')
        await asyncio.sleep(2)
        
        # Evidence collection simulation
        evidence_messages = [
            "📋 **EVIDENCE COLLECTION**\n\n`Digital footprint: ANALYZED`\n`Behavioral patterns: LOGGED`",
            "🔍 **FORENSIC ANALYSIS**\n\n`Browser history: EXTRACTED`\n`Cache files: PRESERVED`",
            "📊 **THREAT METRICS**\n\n`Risk score: 8.7/10`\n`Threat level: CRITICAL`\n`Action required: IMMEDIATE`"
        ]
        
        for message in evidence_messages:
            await client.send_message(chat_id, message, parse_mode='markdown')
            await asyncio.sleep(2)

    async def _phase_4_authority_involvement(self, client, chat_id: int, user_id: int, profile: Dict) -> None:
        """Phase 4: Authority involvement and legal threats"""
        authority = random.choice(list(self.authorities.keys()))
        auth_data = self.authorities[authority]
        agent = random.choice(auth_data['agents'])
        
        await client.send_message(chat_id, f"👮 **AUTHORITY NOTIFICATION**\n\n`{auth_data['name']}`\n`{auth_data['division']}`\n`Agent: {agent}`", parse_mode='markdown')
        await asyncio.sleep(3)
        
        # Legal threats
        legal_messages = [
            f"⚖️ **LEGAL PROCEEDINGS**\n\n`Case forwarded to {auth_data['name']}`\n`Criminal charges: PENDING`",
            "🚨 **FINAL WARNING**\n\n`Cease all activities immediately`\n`Further violations = Legal action`",
            "⏰ **RESPONSE DEADLINE**\n\n`You have 24 hours to respond`\n`Failure to comply = Arrest warrant`"
        ]
        
        for message in legal_messages:
            await client.send_message(chat_id, message, parse_mode='markdown')
            await asyncio.sleep(3)

    async def _phase_5_final_warning(self, client, chat_id: int, user_id: int, profile: Dict) -> None:
        """Phase 5: Final warning with countdown"""
        await client.send_message(chat_id, "💀 **FINAL WARNING**\n\n`Account termination sequence initiated`\n`All data will be permanently deleted`", parse_mode='markdown')
        await asyncio.sleep(2)
        
        # Countdown sequence (shortened for immediate action)
        for i in range(10, 0, -1):
            countdown_msg = f"⏰ **COUNTDOWN: {i} SECONDS**\n\n`Account will be terminated in {i} seconds`\n`Appeal process: CLOSED`"
            await client.send_message(chat_id, countdown_msg, parse_mode='markdown')
            await asyncio.sleep(1)  # Wait 1 second between countdowns
        
        await client.send_message(chat_id, "🚫 **ACCOUNT TERMINATED**\n\n`All data has been permanently erased`\n`Access denied permanently`", parse_mode='markdown')
        
        # Actually execute the termination
        await self._execute_termination(client, chat_id, user_id, profile)

    async def _phase_6_execution(self, client, chat_id: int, user_id: int, profile: Dict) -> None:
        """Phase 6: Final execution and blacklist"""
        await client.send_message(chat_id, "💥 **EXECUTION COMPLETE**\n\n`User has been permanently blacklisted`\n`Global database updated`\n`Access revoked: PERMANENT`", parse_mode='markdown')
        await asyncio.sleep(2)
        
        # Blacklist notification
        blacklist_id = f"BL-{random.randint(10000, 99999)}"
        await client.send_message(chat_id, f"🗄️ **GLOBAL BLACKLIST**\n\n`Entry ID: {blacklist_id}`\n`Status: PERMANENT`\n`Reason: Multiple violations`\n`Appeal: NOT ALLOWED`", parse_mode='markdown')
        
        # Actually execute the termination
        await self._execute_termination(client, chat_id, user_id, profile)

    async def _execute_termination(self, client, chat_id: int, user_id: int, profile: Dict) -> None:
        """Actually execute termination actions"""
        try:
            # Add user to database blacklist
            await self._add_to_blacklist(user_id, "Psychological warfare escalation - spam violations")
            
            # Block user from chat
            try:
                await client.edit_permissions(chat_id, user_id, view_messages=False)
                logger.info(f"User {user_id} blocked from chat {chat_id}")
            except Exception as e:
                logger.warning(f"Could not block user {user_id}: {e}")
            
            # Send final execution messages
            execution_messages = [
                "🔒 **ACCESS REVOKED**\n\n`User permissions: REMOVED`\n`Chat access: DENIED`",
                "📝 **DATABASE UPDATED**\n\n`Blacklist status: ACTIVE`\n`Global network: NOTIFIED`",
                "🚫 **TERMINATION COMPLETE**\n\n`User eliminated from system`\n`Recovery: IMPOSSIBLE`",
                "💀 **FINAL MESSAGE**\n\n`This is what happens to spammers`\n`Consider this a lesson learned`"
            ]
            
            for message in execution_messages:
                await client.send_message(chat_id, message, parse_mode='markdown')
                await asyncio.sleep(2)
            
            # Mark user as terminated
            self.add_terminated_user(user_id)
            
            # Reset escalation to prevent further attacks
            self.escalation_levels[user_id] = 0
            
            logger.info(f"Psychological warfare termination executed for user {user_id}")
            
        except Exception as e:
            logger.error(f"Error executing termination for user {user_id}: {e}")

    async def _add_to_blacklist(self, user_id: int, reason: str) -> None:
        """Add user to database blacklist"""
        try:
            # Import here to avoid circular imports
            import sys
            import os
            sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            
            from database.models import get_db, Blacklist
            
            db_session = next(get_db())
            
            # Check if already blacklisted
            existing = db_session.query(Blacklist).filter(Blacklist.telegram_id == user_id).first()
            if not existing:
                blacklist_entry = Blacklist(
                    telegram_id=user_id,
                    reason=reason,
                    added_by="psychological_warfare_system"
                )
                db_session.add(blacklist_entry)
                db_session.commit()
                logger.info(f"User {user_id} added to blacklist: {reason}")
            
            db_session.close()
            
        except Exception as e:
            logger.error(f"Error adding user {user_id} to blacklist: {e}")

    def is_user_terminated(self, user_id: int) -> bool:
        """Check if user has been terminated"""
        # Check in-memory terminated users
        if user_id in self.terminated_users:
            return True
        
        # Check user profile
        profile = self.target_profiles.get(user_id, {})
        if profile.get('terminated', False):
            self.terminated_users.add(user_id)
            return True
            
        return False

    def _load_terminated_users(self) -> None:
        """Load terminated users from database"""
        try:
            import sys
            import os
            sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            
            from database.models import get_db, Blacklist
            
            db_session = next(get_db())
            
            # Load users blacklisted by psychological warfare system
            blacklisted = db_session.query(Blacklist).filter(
                Blacklist.added_by == "psychological_warfare_system"
            ).all()
            
            for entry in blacklisted:
                self.terminated_users.add(entry.telegram_id)
            
            db_session.close()
            
            logger.info(f"Loaded {len(self.terminated_users)} terminated users from database")
            
        except Exception as e:
            logger.error(f"Error loading terminated users: {e}")

    def add_terminated_user(self, user_id: int) -> None:
        """Add user to terminated list"""
        self.terminated_users.add(user_id)
        if user_id in self.target_profiles:
            self.target_profiles[user_id]['terminated'] = True
            self.target_profiles[user_id]['termination_time'] = datetime.now()

    async def _handle_terminated_user(self, client, chat_id: int, user_id: int) -> None:
        """Handle terminated users who try to spam again"""
        terminated_messages = [
            "💀 **ACCESS DENIED**\n\n`This user has been permanently terminated`\n`No further communication allowed`",
            "🚫 **VIOLATION DETECTED**\n\n`Terminated user attempting to bypass system`\n`Additional penalties applied`",
            "⚰️ **DEAD ACCOUNT**\n\n`This account was eliminated`\n`Why are you still trying?`",
            "🔒 **SYSTEM LOCKDOWN**\n\n`Terminated user detected`\n`Security protocols activated`",
            "💥 **FINAL WARNING**\n\n`You have been terminated`\n`Stop wasting your time`"
        ]
        
        # Send a random message from the terminated messages
        message = random.choice(terminated_messages)
        await client.send_message(chat_id, message, parse_mode='markdown')
        
        # Try to restrict user again if possible
        try:
            await client.edit_permissions(chat_id, user_id, view_messages=False)
        except Exception as e:
            logger.warning(f"Could not restrict terminated user {user_id}: {e}")
        
        logger.info(f"Terminated user {user_id} attempted to spam again")

    async def execute_specialized_attack(self, client, chat_id: int, user_id: int, attack_type: str) -> None:
        """Execute specialized psychological attacks"""
        if attack_type == 'matrix_flood':
            await self._matrix_flood_attack(client, chat_id, user_id)
        elif attack_type == 'reverse_echo':
            await self._reverse_echo_attack(client, chat_id, user_id)
        elif attack_type == 'fake_virus':
            await self._fake_virus_attack(client, chat_id, user_id)
        elif attack_type == 'ai_judge':
            await self._ai_judge_attack(client, chat_id, user_id)
        elif attack_type == 'honeypot_trap':
            await self._honeypot_trap_attack(client, chat_id, user_id)

    async def _matrix_flood_attack(self, client, chat_id: int, user_id: int) -> None:
        """Matrix-style binary flood attack"""
        matrix_messages = [
            "💻 **MATRIX PROTOCOL ACTIVATED**\n\n`01001000 01000001 01000011 01001011 01000101 01000100`",
            "🔢 **HEX OVERFLOW DETECTED**\n\n`DEADBEEF CAFEBABE 1337C0DE F00DBAR`",
            "⚡ **SYSTEM GLITCH**\n\n`ERROR: SPAM_DETECTED\nSTATUS: QUARANTINED\nACTION: TERMINATE`",
            "🌐 **MATRIX PROTOCOL**\n\n`ACCESS DENIED\nSECURITY LEVEL: MAXIMUM\nTHREAT: CONFIRMED`",
            "💥 **SYSTEM OVERRIDE**\n\n`FATAL ERROR: USER_BANNED\nCODE: 0xDEADBEEF`"
        ]
        
        for message in matrix_messages:
            await client.send_message(chat_id, message, parse_mode='markdown')
            await asyncio.sleep(1.5)

    async def _reverse_echo_attack(self, client, chat_id: int, user_id: int) -> None:
        """Reverse and distort their messages"""
        # This would be called with their original message
        pass

    async def _fake_virus_attack(self, client, chat_id: int, user_id: int) -> None:
        """Simulate virus upload and infection"""
        virus_messages = [
            "🦠 **MALWARE DETECTED**\n\n`Virus signature: SPAM_BOT.exe`\n`Threat level: CRITICAL`",
            "📤 **PAYLOAD UPLOAD**\n\n`Target: User device {user_id}`\n`Status: UPLOADING...`",
            "📊 **UPLOAD PROGRESS**\n\n`██████████ 100% COMPLETE`\n`Payload deployed successfully`",
            "💀 **INFECTION COMPLETE**\n\n`Malware successfully uploaded`\n`System compromised`",
            "🚨 **SYSTEM BREACH**\n\n`User device has been infected`\n`All data at risk`"
        ]
        
        for i, message in enumerate(virus_messages):
            if i == 2:  # Progress bar
                progress = "█" * 10
                full_message = f"{message}\n\nProgress: [{progress}] 100%"
            else:
                full_message = message
            await client.send_message(chat_id, full_message, parse_mode='markdown')
            await asyncio.sleep(2)

    async def _ai_judge_attack(self, client, chat_id: int, user_id: int) -> None:
        """AI judge analysis and sentencing"""
        ai_messages = [
            "🤖 **AI JUDGE ACTIVATED**\n\n`Analyzing user behavior patterns...`\n`Neural network: ONLINE`",
            "🧠 **PATTERN ANALYSIS**\n\n`Behavioral score: 2.7/10`\n`Intelligence quotient: 27`\n`Status: UNFIT FOR INTERNET`",
            "📊 **AI VERDICT**\n\n`User classification: CONFIRMED SCAMMER`\n`Threat assessment: MAXIMUM`",
            "⚖️ **AI SENTENCE**\n\n`Punishment: PERMANENT BAN`\n`Reason: Multiple violations`",
            "🚫 **AI EXECUTION**\n\n`Sentence carried out immediately`\n`Appeal: DENIED`"
        ]
        
        for message in ai_messages:
            await client.send_message(chat_id, message, parse_mode='markdown')
            await asyncio.sleep(2)

    async def _honeypot_trap_attack(self, client, chat_id: int, user_id: int) -> None:
        """Honeypot trap simulation"""
        honeypot_messages = [
            "🍯 **HONEYPOT ACTIVATED**\n\n`You have entered a monitored anti-spam zone`\n`All activities are being recorded`",
            "👁️ **SURVEILLANCE ACTIVE**\n\n`Real-time monitoring: ENABLED`\n`Behavior analysis: RUNNING`",
            "📡 **MONITORING STATION**\n\n`User behavior analyzed in real-time`\n`Threat level: CONFIRMED`",
            "🚨 **TRAP TRIGGERED**\n\n`Spam detection honeypot activated`\n`User identified as threat`",
            "💀 **GAME OVER**\n\n`You fell for the honeypot trap`\n`Access permanently revoked`"
        ]
        
        for message in honeypot_messages:
            await client.send_message(chat_id, message, parse_mode='markdown')
            await asyncio.sleep(2)

    def get_user_profile(self, user_id: int) -> Dict:
        """Get or create user psychological profile"""
        if user_id not in self.target_profiles:
            self.target_profiles[user_id] = {
                'first_seen': datetime.now(),
                'attack_count': 0,
                'last_attack': None,
                'escalation_level': 0,
                'preferred_attacks': [],
                'vulnerability_score': random.uniform(0.3, 0.9)
            }
        return self.target_profiles[user_id]

    def update_user_profile(self, user_id: int, attack_type: str) -> None:
        """Update user profile after attack"""
        profile = self.get_user_profile(user_id)
        profile['attack_count'] += 1
        profile['last_attack'] = datetime.now()
        profile['preferred_attacks'].append(attack_type)
        
        # Keep only last 5 attacks
        if len(profile['preferred_attacks']) > 5:
            profile['preferred_attacks'] = profile['preferred_attacks'][-5:]

    def _initialize_advanced_features(self):
        """Initialize advanced psychological warfare features"""
        logger.info("Initializing advanced psychological warfare features")
        
        # Set up processing time tracking
        self.processing_times = {
            'scan': (2, 5),  # (min, max) seconds
            'analysis': (3, 8),
            'threat_assessment': (4, 10),
            'authority_contact': (5, 15),
            'termination': (10, 20)
        }

    async def _simulate_processing_time(self, operation: str) -> float:
        """Simulate realistic processing time for operations"""
        if operation in self.processing_times:
            min_time, max_time = self.processing_times[operation]
            processing_time = random.uniform(min_time, max_time)
            await asyncio.sleep(processing_time)
            return processing_time
        return 0

    def _generate_ai_message(self, message: str, level: str = 'info') -> str:
        """Generate AI-style message with personality"""
        prefix = self.ai_personality['prefix']
        
        if level == 'warning':
            return f"{prefix} ⚠️ {message}"
        elif level == 'error':
            return f"{prefix} ❌ {message}"
        elif level == 'success':
            return f"{prefix} ✅ {message}"
        else:
            return f"{prefix} {message}"

    def _calculate_threat_score(self, user_id: int, message_text: str) -> Dict:
        """Calculate dynamic threat score based on behavior"""
        if user_id not in self.threat_scores:
            self.threat_scores[user_id] = {
                'base_score': 0,
                'persistence_bonus': 0,
                'pattern_bonus': 0,
                'total_score': 0,
                'last_updated': datetime.now()
            }
        
        score_data = self.threat_scores[user_id]
        
        # Base score from message analysis
        base_score = len(re.findall(r'\b(spam|scam|free|money|bitcoin|investment)\b', message_text.lower())) * 2
        
        # Persistence bonus
        if user_id in self.user_behavior_history:
            attempts = len(self.user_behavior_history[user_id])
            persistence_bonus = min(attempts * 3, 15)  # Max 15 points for persistence
        else:
            persistence_bonus = 0
        
        # Pattern bonus
        pattern_bonus = 0
        for profile_name, profile_data in self.spam_profiles.items():
            if any(keyword in message_text.lower() for keyword in profile_data['keywords']):
                pattern_bonus += 5
        
        # Calculate total
        total_score = base_score + persistence_bonus + pattern_bonus
        
        # Update score data
        score_data.update({
            'base_score': base_score,
            'persistence_bonus': persistence_bonus,
            'pattern_bonus': pattern_bonus,
            'total_score': total_score,
            'last_updated': datetime.now()
        })
        
        # Determine threat level
        threat_level = 'low'
        for level, data in self.threat_levels.items():
            if total_score >= data['score']:
                threat_level = level
        
        return {
            'score': total_score,
            'level': threat_level,
            'color': self.threat_levels[threat_level]['color'],
            'action': self.threat_levels[threat_level]['action']
        }

    def _get_user_personalization(self, user_id: int, username: str = None) -> str:
        """Get personalized message for user"""
        if username:
            return f"Hello @{username}. I've been expecting you."
        else:
            return f"Hello User{user_id}. I've been expecting you."

    async def _fake_port_scan(self, client, chat_id: int, user_id: int) -> None:
        """Simulate port scanning with realistic output"""
        await client.send_message(chat_id, "🔍 **PORT SCAN INITIATED**\n\n`Scanning open ports on device...`", parse_mode='markdown')
        
        processing_time = await self._simulate_processing_time('scan')
        
        # Simulate port scan results
        open_ports = random.sample(self.fake_ports, random.randint(3, 6))
        vulnerabilities = random.randint(2, 8)
        
        scan_results = f"📊 **SCAN RESULTS**\n\n`Processing time: {processing_time:.1f}s`\n\n"
        
        for port in open_ports:
            service = {
                22: 'SSH', 80: 'HTTP', 443: 'HTTPS', 8080: 'HTTP-ALT',
                3306: 'MySQL', 5432: 'PostgreSQL', 27017: 'MongoDB',
                6379: 'Redis', 9200: 'Elasticsearch', 11211: 'Memcached'
            }.get(port, 'UNKNOWN')
            
            scan_results += f"`Port {port}: OPEN ({service})`\n"
        
        scan_results += f"\n`Vulnerabilities detected: {vulnerabilities}`\n`Threat level: CRITICAL`"
        
        await client.send_message(chat_id, scan_results, parse_mode='markdown')

    async def _fake_network_map(self, client, chat_id: int, user_id: int) -> None:
        """Simulate network mapping"""
        await client.send_message(chat_id, "🌐 **NETWORK MAPPING**\n\n`Mapping connected devices...`", parse_mode='markdown')
        
        processing_time = await self._simulate_processing_time('analysis')
        
        device_count = random.randint(8, 15)
        devices = random.sample(self.fake_devices, min(device_count, len(self.fake_devices)))
        
        network_map = f"📡 **NETWORK TOPOLOGY**\n\n`Processing time: {processing_time:.1f}s`\n\n"
        network_map += f"`Connected devices found: {device_count}`\n\n"
        
        for i, device in enumerate(devices[:5], 1):  # Show first 5 devices
            network_map += f"`Device[{i}]: {device}`\n"
        
        if len(devices) > 5:
            network_map += f"`... and {len(devices) - 5} more devices`\n"
        
        network_map += f"\n`Network security: COMPROMISED`"
        
        await client.send_message(chat_id, network_map, parse_mode='markdown')

    async def _fake_ip_reporting(self, client, chat_id: int, user_id: int) -> None:
        """Simulate IP reporting to authorities"""
        fake_ip = random.choice(self.fake_ips)
        
        await client.send_message(chat_id, f"🌍 **IP TRACKING**\n\n`IP Address: {fake_ip}`\n`Location: Multiple jurisdictions`", parse_mode='markdown')
        
        processing_time = await self._simulate_processing_time('authority_contact')
        
        report_message = f"📋 **IP REPORTED**\n\n`Processing time: {processing_time:.1f}s`\n\n"
        report_message += f"`IP {fake_ip} reported to Abuse Database`\n"
        report_message += f"`Status: ACTIVE BLOCK`\n"
        report_message += f"`Global blacklist: UPDATED`\n"
        report_message += f"`Law enforcement: NOTIFIED`"
        
        await client.send_message(chat_id, report_message, parse_mode='markdown')

    async def _fake_bitcoin_miner(self, client, chat_id: int, user_id: int) -> None:
        """Simulate Bitcoin mining on user's device"""
        await client.send_message(chat_id, "⛏️ **CRYPTO MINER ACTIVATED**\n\n`Starting crypto miner on your device...`", parse_mode='markdown')
        
        processing_time = await self._simulate_processing_time('analysis')
        
        hashrate = random.uniform(1.5, 4.2)
        wallet = f"0x{random.randint(1000000, 9999999):X}...{random.randint(1000000, 9999999):X}"
        
        miner_status = f"💰 **MINING STATUS**\n\n`Processing time: {processing_time:.1f}s`\n\n"
        miner_status += f"`Hashrate: {hashrate:.1f} MH/s`\n"
        miner_status += f"`Wallet: {wallet}`\n"
        miner_status += f"`Status: ACTIVE`\n"
        miner_status += f"`Your device: COMPROMISED`"
        
        await client.send_message(chat_id, miner_status, parse_mode='markdown')

    async def _fake_encryption_warning(self, client, chat_id: int, user_id: int) -> None:
        """Simulate encryption of user's chats"""
        encryption_key = f"0x{random.randint(1000000, 9999999):X}"
        
        await client.send_message(chat_id, "🔐 **ENCRYPTION WARNING**\n\n`Your chats are being encrypted`\n`Key: {encryption_key}`", parse_mode='markdown')
        
        # Progress bar simulation
        for i in range(1, 11):
            progress = "█" * i + "░" * (10 - i)
            percentage = i * 10
            await client.send_message(chat_id, f"`Progress: {progress} {percentage}%`", parse_mode='markdown')
            await asyncio.sleep(0.5)
        
        await client.send_message(chat_id, "✅ **ENCRYPTION COMPLETE**\n\n`All your data is now encrypted`\n`Recovery: IMPOSSIBLE`", parse_mode='markdown')

    async def _matrix_flood_attack(self, client, chat_id: int, user_id: int) -> None:
        """Enhanced Matrix-style binary flood attack"""
        await client.send_message(chat_id, "💻 **MATRIX PROTOCOL ACTIVATED**\n\n`Initiating binary flood sequence...`", parse_mode='markdown')
        
        for effect in self.matrix_effects:
            await client.send_message(chat_id, f"`{effect}`", parse_mode='markdown')
            await asyncio.sleep(1)
        
        # Add glitch effects
        glitch_messages = [
            "🌐 **SYSTEM GLITCH**\n\n`Matrix anomaly detected`\n`Reality distortion: ACTIVE`",
            "⚡ **DIGITAL STORM**\n\n`Binary rain initiated`\n`Code corruption: IN PROGRESS`",
            "💥 **MATRIX OVERRIDE**\n\n`System takeover complete`\n`User control: LOST`"
        ]
        
        for message in glitch_messages:
            await client.send_message(chat_id, message, parse_mode='markdown')
            await asyncio.sleep(1.5)

    async def _captcha_hell_attack(self, client, chat_id: int, user_id: int) -> None:
        """Infinite captcha hell with impossible challenges"""
        await client.send_message(chat_id, "🤖 **CAPTCHA VERIFICATION**\n\n`Prove you're human to continue...`", parse_mode='markdown')
        
        for i in range(5):
            captcha = random.choice(self.captcha_hell)
            await client.send_message(chat_id, f"**Challenge {i+1}:**\n`{captcha}`", parse_mode='markdown')
            await asyncio.sleep(2)
            
            # Always say wrong answer
            await client.send_message(chat_id, "❌ **INCORRECT**\n\n`Try again...`", parse_mode='markdown')
            await asyncio.sleep(1)
        
        await client.send_message(chat_id, "🚫 **VERIFICATION FAILED**\n\n`Too many failed attempts`\n`Access permanently denied`", parse_mode='markdown')

    def _detect_chat_patterns(self, message_text: str) -> List[str]:
        """Detect spammy chat patterns"""
        patterns = []
        
        pattern_detectors = {
            'greeting_spam': r'\b(hi|hello|hey)\s+(dear|sweet|honey|baby)\b',
            'investment_spam': r'\b(investment|profit|money|earn|rich)\b',
            'urgency_spam': r'\b(urgent|limited|act now|last chance)\b',
            'romance_spam': r'\b(love|romance|marriage|single|meet)\b',
            'lottery_spam': r'\b(lottery|winner|prize|jackpot|million)\b'
        }
        
        for pattern_name, regex in pattern_detectors.items():
            if re.search(regex, message_text.lower()):
                patterns.append(pattern_name)
        
        return patterns

    def _predict_next_behavior(self, user_id: int) -> str:
        """Predict user's next behavior based on history"""
        if user_id in self.user_behavior_history:
            history = self.user_behavior_history[user_id]
            if len(history) >= 2:
                # Simple prediction based on last actions
                last_action = history[-1]
                if 'greeting' in last_action:
                    return "Typing detected... your next word will be: 'dear'"
                elif 'investment' in last_action:
                    return "Typing detected... your next word will be: 'profit'"
                elif 'romance' in last_action:
                    return "Typing detected... your next word will be: 'love'"
        
        return "Typing detected... analyzing behavior patterns..."

    async def _silent_treatment_mode(self, client, chat_id: int, user_id: int) -> None:
        """Silent treatment mode - often more terrifying than noise"""
        await client.send_message(chat_id, "🔇 **SILENT MODE ACTIVATED**\n\n`All communications suspended`\n`Surveillance: ACTIVE`", parse_mode='markdown')
        
        # Go silent for a while
        await asyncio.sleep(5)
        
        await client.send_message(chat_id, "👁️ **SURVEILLANCE ACTIVE**\n\n`I'm watching you...`\n`Silence speaks volumes`", parse_mode='markdown')

    async def _loop_reality_trick(self, client, chat_id: int, user_id: int, original_message: str) -> None:
        """Replay their message with timestamp as if time loop detected"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        await client.send_message(chat_id, "🔄 **TIME LOOP DETECTED**\n\n`Replaying last message...`", parse_mode='markdown')
        await asyncio.sleep(2)
        
        loop_message = f"⏰ **MESSAGE REPLAY**\n\n`Timestamp: {timestamp}`\n`Content: {original_message}`\n`Status: LOOPING`"
        await client.send_message(chat_id, loop_message, parse_mode='markdown')

    async def _offline_surveillance_report(self, client, chat_id: int, user_id: int) -> None:
        """Report offline intrusion attempts"""
        if user_id in self.offline_surveillance:
            attempts = self.offline_surveillance[user_id]
        else:
            attempts = random.randint(1, 5)
            self.offline_surveillance[user_id] = attempts
        
        await client.send_message(chat_id, "📡 **OFFLINE SURVEILLANCE REPORT**\n\n`While offline, {attempts} intrusion attempts were logged`\n`User flagged for aggressive behavior`\n`Resuming countermeasures now`", parse_mode='markdown')

    async def _meme_flood_mode(self, client, chat_id: int, user_id: int) -> None:
        """Drop memes after serious scare sequence"""
        meme_messages = [
            "🎭 **PRANK COMPLETE**\n\n`You just got pranked!`\n`This was all a simulation`",
            "😂 **GOTCHA!**\n\n`Never gonna give you up...`\n`Never gonna let you down...`",
            "🎪 **CIRCUS MODE**\n\n`Welcome to the greatest show on Earth`\n`You're the main attraction!`",
            "🎯 **BULLSEYE**\n\n`Target acquired`\n`Prank successful`",
            "🎨 **ART MODE**\n\n`This was performance art`\n`You were the canvas`"
        ]
        
        for message in meme_messages:
            await client.send_message(chat_id, message, parse_mode='markdown')
            await asyncio.sleep(1)
