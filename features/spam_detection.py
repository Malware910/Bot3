import re
import random
import time
import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)

class SpamDetector:
    def __init__(self):
        # Enhanced spam keywords with categories
        self.spam_keywords = {
            'urgent': ['urgent', 'emergency', 'immediate', 'quick', 'fast', 'now', 'hurry', 'last chance'],
            'money': ['money', 'cash', 'dollar', 'euro', 'bitcoin', 'crypto', 'investment', 'profit', 'earn', 'rich', 'wealth', 'fortune'],
            'lottery': ['lottery', 'winner', 'prize', 'jackpot', 'win', 'won', 'claim', 'million', 'billion'],
            'dating': ['dating', 'single', 'meet', 'love', 'romance', 'relationship', 'marriage', 'dear', 'honey', 'baby'],
            'pharma': ['viagra', 'cialis', 'medicine', 'drug', 'pill', 'prescription', 'health', 'treatment', 'cure'],
            'scam': ['scam', 'fraud', 'fake', 'spam', 'bot', 'automated', 'suspicious'],
            'suspicious': ['click here', 'free', 'limited time', 'act now', 'don\'t miss', 'exclusive', 'work from home', 'work at home', 'earn money', 'make money', 'easy money', 'quick cash'],
            'malware': ['virus', 'hack', 'security', 'password', 'account', 'login', 'verify', 'update', 'scan'],
            'spam_indicators': ['buy now', 'discount', 'offer', 'sale', 'deal', 'cheap', 'affordable', 'best price', 'lowest price'],
            'romance_scam': ['dear', 'love', 'romance', 'marriage', 'single', 'meet', 'honey', 'baby', 'sweetheart'],
            'crypto_scam': ['bitcoin', 'crypto', 'investment', 'profit', 'earn', 'trading', 'wallet', 'mining'],
            'pharma_scam': ['viagra', 'medicine', 'drug', 'pill', 'prescription', 'treatment', 'cure', 'health'],
            'lottery_scam': ['lottery', 'winner', 'prize', 'jackpot', 'win', 'claim', 'million', 'billion']
        }
        
        # Weighted scoring system
        self.keyword_weights = {
            'urgent': 2.0,
            'money': 3.0,
            'lottery': 4.0,
            'dating': 1.5,
            'pharma': 3.5,
            'scam': 5.0,
            'suspicious': 2.5,
            'malware': 4.0,
            'spam_indicators': 2.0
        }
        
        # Rate limiting settings
        self.rate_limit_messages = 5
        self.rate_limit_window = 60  # seconds
        self.user_message_times = {}
        
        # Spam score thresholds
        self.spam_score_threshold = 1.5  # Even more sensitive for psychological warfare
        self.block_threshold = 8.0       # Lowered block threshold for faster response
        
        # Continuous spammer detection
        self.spam_violations = {}  # Track violations per user
        self.max_violations = 3    # Max violations before auto-block
        self.violation_window = 300  # 5 minutes window
        
        # Scare tactics configuration
        self.scare_tactics = {
            'fake_security_scan': True,
            'fake_ban_warning': True,
            'reverse_tracking': True,
            'glitch_matrix': True,
            'mirror_distortion': True,
            'fake_ransomware': True,
            'fake_hacking': True,
            'fake_fbi_warning': True,
            'endless_captcha': True,
            'fake_self_destruct': True,
            'fake_ai_judge': True,
            'virus_upload': True,
            'error_flood': True,
            'blacklist_database': True,
            'honeypot_trap': True
        }

    def analyze_message(self, message_text: str, user_id: int, chat_id: int) -> Dict:
        """Analyze message for spam indicators"""
        try:
            message_lower = message_text.lower()
            spam_score = 0.0
            keywords_found = []
            
            # Check for spam keywords
            for category, keywords in self.spam_keywords.items():
                for keyword in keywords:
                    if keyword in message_lower:
                        weight = self.keyword_weights.get(category, 1.0)
                        spam_score += weight
                        keywords_found.append(f"{keyword} ({category})")
            
            # Check for suspicious patterns
            if re.search(r'[A-Z]{3,}', message_text):  # ALL CAPS
                spam_score += 1.5
                keywords_found.append("ALL_CAPS")
            
            if re.search(r'[!]{2,}', message_text):  # Multiple exclamation marks
                spam_score += 1.0
                keywords_found.append("MULTIPLE_EXCLAMATIONS")
            
            if re.search(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', message_text):
                spam_score += 2.0
                keywords_found.append("SUSPICIOUS_LINK")
            
            # Check rate limiting
            if self._is_rate_limited(user_id):
                spam_score += 3.0
                keywords_found.append("RATE_LIMIT_EXCEEDED")
            
            # Determine action based on score
            action_taken = 'none'
            if spam_score >= self.block_threshold:
                action_taken = 'block'
            elif spam_score >= self.spam_score_threshold:
                action_taken = 'warn'
            
            return {
                'is_spam': spam_score >= self.spam_score_threshold,
                'spam_score': round(spam_score, 2),
                'keywords_found': keywords_found,
                'action_taken': action_taken,
                'user_id': user_id,
                'chat_id': chat_id,
                'message': message_text
            }
            
        except Exception as e:
            logger.error(f"Error analyzing message: {e}")
            return {
                'is_spam': False,
                'spam_score': 0.0,
                'keywords_found': [],
                'action_taken': 'none',
                'user_id': user_id,
                'chat_id': chat_id,
                'message': message_text
            }

    def _is_rate_limited(self, user_id: int) -> bool:
        """Check if user is sending messages too quickly"""
        current_time = time.time()
        if user_id not in self.user_message_times:
            self.user_message_times[user_id] = []
        
        # Remove old timestamps
        self.user_message_times[user_id] = [
            t for t in self.user_message_times[user_id] 
            if current_time - t < self.rate_limit_window
        ]
        
        # Add current timestamp
        self.user_message_times[user_id].append(current_time)
        
        # Check if too many messages
        return len(self.user_message_times[user_id]) > self.rate_limit_messages

    def track_spam_violation(self, user_id: int) -> bool:
        """Track spam violations and return True if user should be auto-blocked"""
        current_time = time.time()
        
        if user_id not in self.spam_violations:
            self.spam_violations[user_id] = []
        
        # Remove old violations
        self.spam_violations[user_id] = [
            t for t in self.spam_violations[user_id] 
            if current_time - t < self.violation_window
        ]
        
        # Add current violation
        self.spam_violations[user_id].append(current_time)
        
        # Check if user should be auto-blocked
        violation_count = len(self.spam_violations[user_id])
        logger.warning(f"User {user_id} has {violation_count} spam violations in {self.violation_window}s window")
        
        return violation_count >= self.max_violations

    def get_violation_count(self, user_id: int) -> int:
        """Get current violation count for a user"""
        current_time = time.time()
        
        if user_id not in self.spam_violations:
            return 0
        
        # Remove old violations and return count
        self.spam_violations[user_id] = [
            t for t in self.spam_violations[user_id] 
            if current_time - t < self.violation_window
        ]
        
        return len(self.spam_violations[user_id])

    async def execute_scare_sequence(self, client, chat_id: int, user_id: int, message_text: str, username: str = None) -> None:
        """Execute a comprehensive psychological warfare attack with advanced features"""
        try:
            # Import and use the new psychological warfare system
            from features.psychological_warfare import PsychologicalWarfare
            
            # Initialize psychological warfare
            psy_war = PsychologicalWarfare()
            
            # Execute the advanced psychological attack with username
            await psy_war.execute_psychological_attack(client, chat_id, user_id, message_text, username)
            
            # Update user profile
            psy_war.update_user_profile(user_id, 'psychological_attack')
            
            # Add some randomness for variety - occasionally trigger meme mode
            if random.random() < 0.1:  # 10% chance
                await psy_war._meme_flood_mode(client, chat_id, user_id)
                
        except Exception as e:
            logger.error(f"Error executing psychological attack: {e}")
            # Fallback to old scare sequence if psychological warfare fails
            await self._execute_fallback_scare_sequence(client, chat_id, user_id, message_text)

    async def _send_dramatic_intro(self, client, chat_id: int, user_id: int) -> None:
        """Send dramatic sci-fi style introduction"""
        intro_messages = [
            "🚨 **SYSTEM ALERT**\n\n`INITIALIZING ANTI-SPAM PROTOCOLS`",
            "⚡ **NEURAL NETWORK ACTIVATED**\n\n`SCANNING FOR MALICIOUS PATTERNS`",
            "🔍 **QUANTUM DETECTION MATRIX**\n\n`ANALYZING USER BEHAVIOR SIGNATURES`",
            "🌐 **CYBERSPACE MONITORING**\n\n`DETECTING AUTOMATED THREATS`"
        ]
        
        intro = random.choice(intro_messages)
        await client.send_message(chat_id, intro, parse_mode='markdown')
        await asyncio.sleep(1.5)

    async def _send_dramatic_conclusion(self, client, chat_id: int, user_id: int) -> None:
        """Send dramatic sci-fi style conclusion"""
        conclusion_messages = [
            "💀 **THREAT NEUTRALIZED**\n\n`USER QUARANTINED - MONITORING CONTINUES`",
            "🛡️ **DEFENSE MATRIX ACTIVE**\n\n`FURTHER VIOLATIONS WILL RESULT IN PERMANENT BAN`",
            "⚖️ **AI JUDGMENT RENDERED**\n\n`ACCOUNT STATUS: UNDER SURVEILLANCE`",
            "🔒 **SECURITY PROTOCOLS ENFORCED**\n\n`CONTINUED SPAMMING = IMMEDIATE TERMINATION`"
        ]
        
        conclusion = random.choice(conclusion_messages)
        await client.send_message(chat_id, conclusion, parse_mode='markdown')

    async def _execute_tactic(self, tactic: str, client, chat_id: int, user_id: int, message_text: str) -> None:
        """Execute a specific scare tactic"""
        try:
            if tactic == 'fake_security_scan':
                await self._fake_security_scan(client, chat_id, user_id)
            elif tactic == 'fake_ban_warning':
                await self._fake_ban_warning(client, chat_id, user_id)
            elif tactic == 'reverse_tracking':
                await self._reverse_tracking_simulation(client, chat_id, user_id)
            elif tactic == 'glitch_matrix':
                await self._glitch_matrix_mode(client, chat_id, user_id)
            elif tactic == 'mirror_distortion':
                await self._mirror_distortion_attack(client, chat_id, user_id, message_text)
            elif tactic == 'fake_ransomware':
                await self._fake_ransomware_threat(client, chat_id, user_id)
            elif tactic == 'fake_hacking':
                await self._fake_hacking_commands(client, chat_id, user_id)
            elif tactic == 'fake_fbi_warning':
                await self._fake_fbi_warning(client, chat_id, user_id)
            elif tactic == 'endless_captcha':
                await self._endless_captcha_trap(client, chat_id, user_id)
            elif tactic == 'fake_self_destruct':
                await self._fake_self_destruct(client, chat_id, user_id)
            elif tactic == 'fake_ai_judge':
                await self._fake_ai_judge(client, chat_id, user_id)
            elif tactic == 'virus_upload':
                await self._virus_upload_simulation(client, chat_id, user_id)
            elif tactic == 'error_flood':
                await self._looped_error_flood(client, chat_id, user_id)
            elif tactic == 'blacklist_database':
                await self._fake_blacklist_database(client, chat_id, user_id)
            elif tactic == 'honeypot_trap':
                await self._honeypot_trap(client, chat_id, user_id)
                
        except Exception as e:
            logger.error(f"Error executing tactic {tactic}: {e}")

    async def _fake_security_scan(self, client, chat_id: int, user_id: int) -> None:
        """Fake sci-fi security scan with realistic progress"""
        scan_phases = [
            ("🔍 **QUANTUM SCAN INITIATED**\n\n`ANALYZING NEURAL PATTERNS`", 15),
            ("📡 **DEEP NETWORK PROBE**\n\n`MAPPING DIGITAL FOOTPRINT`", 35),
            ("🛡️ **THREAT MATRIX ANALYSIS**\n\n`DETECTING MALWARE SIGNATURES`", 55),
            ("⚡ **BEHAVIORAL PATTERN SCAN**\n\n`IDENTIFYING AUTOMATED SEQUENCES`", 75),
            ("🚨 **SECURITY VIOLATION CONFIRMED**\n\n`MULTIPLE THREAT INDICATORS DETECTED`", 90),
            ("💀 **THREAT CLASSIFICATION**\n\n`USER FLAGGED AS SPAM BOT - LEVEL CRITICAL`", 100)
        ]
        
        for phase, progress in scan_phases:
            # Create realistic progress bar
            filled = int(progress / 10)
            progress_bar = "█" * filled + "░" * (10 - filled)
            
            # Add random system messages
            system_msgs = [
                f"`SCAN PHASE: {progress}% COMPLETE`",
                f"`THREAT LEVEL: {random.choice(['LOW', 'MEDIUM', 'HIGH', 'CRITICAL'])}`",
                f"`ANALYSIS TIME: {random.randint(1, 5)}.{(random.randint(0, 99)):02d}s`"
            ]
            
            full_message = f"{phase}\n\nProgress: [{progress_bar}] {progress}%\n{random.choice(system_msgs)}"
            await client.send_message(chat_id, full_message, parse_mode='markdown')
            await asyncio.sleep(random.uniform(1.5, 3.0))

    async def _fake_ban_warning(self, client, chat_id: int, user_id: int) -> None:
        """Fake ban warning with countdown"""
        warnings = [
            "🚫 **ACCOUNT SUSPENSION WARNING**\n\nMultiple violations detected.",
            "⏰ **BAN COUNTDOWN**\n\nAccount will be permanently banned in:",
            "🕐 **TIME REMAINING: 5 MINUTES**\n\nAppeal process initiated...",
            "⚠️ **FINAL WARNING**\n\nAccount suspension in progress...",
            "🚨 **BAN IMMINENT**\n\nLast chance to appeal: 60 seconds remaining..."
        ]
        
        for i, warning in enumerate(warnings):
            countdown = 5 - i
            full_message = f"{warning}\n\n⏳ Countdown: {countdown} minutes"
            await client.send_message(chat_id, full_message, parse_mode='markdown')
            await asyncio.sleep(3)

    async def _reverse_tracking_simulation(self, client, chat_id: int, user_id: int) -> None:
        """Reverse tracking simulation"""
        tracking_messages = [
            "🕵️ **REVERSE TRACKING INITIATED**\n\nTracing user location...",
            "📍 **LOCATION DETECTED**\n\nIP: 192.168.1.xxx\nISP: Suspicious Provider",
            "🌍 **GEO-LOCATION**\n\nCountry: Unknown\nCity: Tracking...",
            "📱 **DEVICE FINGERPRINT**\n\nDevice ID: SPAM_BOT_xxx\nOS: Automated System",
            "🚨 **TRACKING COMPLETE**\n\nUser location logged for security review."
        ]
        
        for message in tracking_messages:
            await client.send_message(chat_id, message, parse_mode='markdown')
            await asyncio.sleep(2)

    async def _glitch_matrix_mode(self, client, chat_id: int, user_id: int) -> None:
        """Glitch and matrix mode with binary/hex code"""
        matrix_messages = [
            "💻 **MATRIX MODE ACTIVATED**\n\n`01001000 01000001 01000011 01001011 01000101 01000100`",
            "🔢 **HEX OVERFLOW**\n\n`DEADBEEF CAFEBABE 1337C0DE F00DBAR`",
            "⚡ **SYSTEM GLITCH**\n\n`ERROR: SPAM_DETECTED\nSTATUS: QUARANTINED\nACTION: TERMINATE`",
            "🌐 **MATRIX PROTOCOL**\n\n`ACCESS DENIED\nSECURITY LEVEL: MAXIMUM\nTHREAT: CONFIRMED`",
            "💥 **SYSTEM OVERRIDE**\n\n`FATAL ERROR: USER_BANNED\nCODE: 0xDEADBEEF`"
        ]
        
        for message in matrix_messages:
            await client.send_message(chat_id, message, parse_mode='markdown')
            await asyncio.sleep(1.5)

    async def _mirror_distortion_attack(self, client, chat_id: int, user_id: int, original_message: str) -> None:
        """Mirror and distort their original message"""
        distortions = [
            f"🪞 **MESSAGE MIRRORED**\n\n`{original_message[::-1]}`",
            f"🌀 **DISTORTED ECHO**\n\n`{self._distort_text(original_message)}`",
            f"🔀 **SCRAMBLED**\n\n`{self._scramble_text(original_message)}`",
            f"🔄 **REVERSE ECHO**\n\n`{self._reverse_words(original_message)}`",
            f"💫 **GLITCH ECHO**\n\n`{self._glitch_text(original_message)}`"
        ]
        
        for distortion in distortions:
            await client.send_message(chat_id, distortion, parse_mode='markdown')
            await asyncio.sleep(2)

    async def _fake_ransomware_threat(self, client, chat_id: int, user_id: int) -> None:
        """Fake ransomware threat simulation"""
        ransomware_messages = [
            "🔒 **ENCRYPTION PROCESS**\n\nInitializing chat encryption...",
            "📊 **ENCRYPTION PROGRESS**\n\n`████████░░ 80% COMPLETE`",
            "⚠️ **WARNING**\n\nAll messages will be encrypted in 30 seconds",
            "🚨 **ENCRYPTION COMPLETE**\n\nChat history has been secured",
            "💀 **RANSOMWARE DETECTED**\n\nYour account has been compromised!"
        ]
        
        for i, message in enumerate(ransomware_messages):
            if i == 1:  # Progress bar message
                progress = "█" * 8 + "░" * 2
                full_message = f"{message}\n\nProgress: [{progress}] 80%"
            else:
                full_message = message
            await client.send_message(chat_id, full_message, parse_mode='markdown')
            await asyncio.sleep(2)

    async def _fake_hacking_commands(self, client, chat_id: int, user_id: int) -> None:
        """Fake hacking commands simulation"""
        hacking_messages = [
            "💻 **TERMINAL ACCESS**\n\n`$ sudo hack_user {user_id}`",
            "🔍 **SCANNING**\n\n`$ nmap -sS {user_id}.telegram.local`",
            "📡 **PACKET INTERCEPTION**\n\n`$ tcpdump -i any host {user_id}`",
            "🛠️ **EXPLOIT EXECUTION**\n\n`$ ./exploit.sh --target={user_id}`",
            "🚨 **HACK COMPLETE**\n\n`$ echo \"User {user_id} compromised\"`"
        ]
        
        for message in hacking_messages:
            await client.send_message(chat_id, message, parse_mode='markdown')
            await asyncio.sleep(2)

    async def _fake_fbi_warning(self, client, chat_id: int, user_id: int) -> None:
        """Fake sci-fi FBI/Cyber Division warning"""
        fbi_phases = [
            ("🚔 **CYBER DIVISION ALERT**\n\n`FEDERAL BUREAU OF INVESTIGATION`\n`CYBERCRIME TASK FORCE`", 2),
            ("⚠️ **OFFICIAL NOTICE**\n\n`CASE ID: FBI-CYBER-{user_id}-{random.randint(1000, 9999)}`\n`STATUS: UNDER INVESTIGATION`", 3),
            ("👮 **AGENT ASSIGNMENT**\n\n`SPECIAL AGENT: {random.choice(['Smith', 'Johnson', 'Williams', 'Brown'])}`\n`DIVISION: CYBER THREAT RESPONSE`", 2),
            ("🔍 **EVIDENCE COLLECTION**\n\n`DIGITAL FOOTPRINT: TRACKED`\n`BEHAVIOR PATTERNS: ANALYZED`\n`THREAT LEVEL: CONFIRMED`", 3),
            ("🚨 **FINAL WARNING**\n\n`CEASE ALL AUTOMATED ACTIVITIES IMMEDIATELY`\n`FURTHER VIOLATIONS = FEDERAL PROSECUTION`\n`RESPONSE TIME: 30 SECONDS`", 4)
        ]
        
        for phase, delay in fbi_phases:
            await client.send_message(chat_id, phase, parse_mode='markdown')
            await asyncio.sleep(delay)

    async def _endless_captcha_trap(self, client, chat_id: int, user_id: int) -> None:
        """Endless captcha trap"""
        captcha_messages = [
            "🤖 **CAPTCHA VERIFICATION**\n\nPlease solve: 2 + 2 = ?",
            "🔢 **SECURITY CHECK**\n\nEnter the code: 123456",
            "✅ **VERIFICATION FAILED**\n\nPlease try again: What is 5 x 5?",
            "🔄 **ANOTHER CAPTCHA**\n\nSolve: 10 - 3 = ?",
            "⏳ **VERIFICATION PENDING**\n\nPlease wait while we verify..."
        ]
        
        for _ in range(3):  # Send 3 captchas
            for message in captcha_messages:
                await client.send_message(chat_id, message, parse_mode='markdown')
                await asyncio.sleep(2)

    async def _fake_self_destruct(self, client, chat_id: int, user_id: int) -> None:
        """Fake self-destruct countdown"""
        countdown_messages = [
            "💥 **SELF-DESTRUCT SEQUENCE**\n\nAccount deletion initiated...",
            "⏰ **COUNTDOWN: 10 SECONDS**\n\nAll data will be permanently erased",
            "🚨 **COUNTDOWN: 5 SECONDS**\n\nFinal warning - account will vanish",
            "💀 **COUNTDOWN: 3 SECONDS**\n\nGoodbye forever...",
            "💥 **ACCOUNT TERMINATED**\n\nAll data has been destroyed"
        ]
        
        for i, message in enumerate(countdown_messages):
            countdown = 10 - (i * 2)
            if countdown > 0:
                full_message = f"{message}\n\n⏳ {countdown} seconds remaining"
            else:
                full_message = message
            await client.send_message(chat_id, full_message, parse_mode='markdown')
            await asyncio.sleep(2)

    async def _fake_ai_judge(self, client, chat_id: int, user_id: int) -> None:
        """Fake AI judge analysis"""
        ai_messages = [
            "🤖 **AI JUDGE ACTIVATED**\n\nAnalyzing user behavior patterns...",
            "🧠 **NEURAL NETWORK ANALYSIS**\n\nPattern recognition: SPAM DETECTED",
            "📊 **AI VERDICT**\n\nUser classification: CONFIRMED SCAMMER",
            "⚖️ **AI SENTENCE**\n\nPunishment: PERMANENT BAN",
            "🚫 **AI EXECUTION**\n\nSentence carried out immediately"
        ]
        
        for message in ai_messages:
            await client.send_message(chat_id, message, parse_mode='markdown')
            await asyncio.sleep(2)

    async def _virus_upload_simulation(self, client, chat_id: int, user_id: int) -> None:
        """Virus upload simulation"""
        virus_messages = [
            "🦠 **VIRUS DETECTED**\n\nMalware signature: SPAM_BOT.exe",
            "📤 **UPLOADING PAYLOAD**\n\nTarget: User device {user_id}",
            "📊 **UPLOAD PROGRESS**\n\n`██████████ 100% COMPLETE`",
            "💀 **VIRUS DEPLOYED**\n\nMalware successfully uploaded to target",
            "🚨 **SYSTEM COMPROMISED**\n\nUser device has been infected"
        ]
        
        for i, message in enumerate(virus_messages):
            if i == 2:  # Progress bar
                progress = "█" * 10
                full_message = f"{message}\n\nProgress: [{progress}] 100%"
            else:
                full_message = message
            await client.send_message(chat_id, full_message, parse_mode='markdown')
            await asyncio.sleep(2)

    async def _looped_error_flood(self, client, chat_id: int, user_id: int) -> None:
        """Looped error flood"""
        error_messages = [
            "❌ **ERROR 404**\n\nUser account not found",
            "💥 **SYSTEM ERROR**\n\nMemory overflow detected",
            "🚫 **ACCESS DENIED**\n\nPermission level insufficient",
            "⚠️ **WARNING**\n\nMultiple security violations",
            "💀 **FATAL ERROR**\n\nSystem crash imminent"
        ]
        
        for _ in range(5):  # Flood with errors
            for message in error_messages:
                await client.send_message(chat_id, message, parse_mode='markdown')
                await asyncio.sleep(0.5)

    async def _fake_blacklist_database(self, client, chat_id: int, user_id: int) -> None:
        """Fake blacklist database entry"""
        blacklist_messages = [
            "🗄️ **BLACKLIST DATABASE**\n\nAccessing global spam database...",
            "📝 **ENTRY CREATED**\n\nUser {user_id} added to blacklist",
            "🌍 **GLOBAL SYNC**\n\nBlacklist synchronized across all servers",
            "🚫 **PERMANENT MARK**\n\nUser permanently flagged as spammer",
            "📊 **DATABASE STATUS**\n\nEntry confirmed: SPAMMER_LEVEL_MAXIMUM"
        ]
        
        for message in blacklist_messages:
            await client.send_message(chat_id, message, parse_mode='markdown')
            await asyncio.sleep(2)

    async def _honeypot_trap(self, client, chat_id: int, user_id: int) -> None:
        """Honeypot trap message"""
        honeypot_messages = [
            "🍯 **HONEYPOT ACTIVATED**\n\nYou have entered a monitored anti-spam zone",
            "👁️ **SURVEILLANCE ACTIVE**\n\nAll activities are being recorded",
            "📡 **MONITORING STATION**\n\nUser behavior analyzed in real-time",
            "🚨 **TRAP TRIGGERED**\n\nSpam detection honeypot activated",
            "💀 **GAME OVER**\n\nYou fell for the honeypot trap"
        ]
        
        for message in honeypot_messages:
            await client.send_message(chat_id, message, parse_mode='markdown')
            await asyncio.sleep(2)

    # Helper methods for text distortion
    def _distort_text(self, text: str) -> str:
        """Distort text with random characters"""
        distorted = ""
        for char in text:
            if random.random() < 0.3:
                distorted += random.choice("!@#$%^&*()_+-=[]{}|;:,.<>?")
            else:
                distorted += char
        return distorted

    def _scramble_text(self, text: str) -> str:
        """Scramble text randomly"""
        words = text.split()
        random.shuffle(words)
        return " ".join(words)

    def _reverse_words(self, text: str) -> str:
        """Reverse word order"""
        words = text.split()
        return " ".join(words[::-1])

    def _glitch_text(self, text: str) -> str:
        """Add glitch effects to text"""
        glitched = ""
        for char in text:
            if random.random() < 0.2:
                glitched += random.choice("01")
            else:
                glitched += char
        return glitched

    # Database methods (existing)
    def is_user_blacklisted(self, db_session, user_id: int) -> bool:
        """Check if user is blacklisted"""
        try:
            from database.models import Blacklist
            blacklisted = db_session.query(Blacklist).filter(
                Blacklist.telegram_id == user_id
            ).first()
            return blacklisted is not None
        except Exception as e:
            logger.error(f"Error checking blacklist: {e}")
            return False

    def is_user_whitelisted(self, db_session, user_id: int) -> bool:
        """Check if user is whitelisted"""
        try:
            from database.models import Whitelist
            whitelisted = db_session.query(Whitelist).filter(
                Whitelist.telegram_id == user_id
            ).first()
            return whitelisted is not None
        except Exception as e:
            logger.error(f"Error checking whitelist: {e}")
            return False

    def add_user_to_blacklist(self, db_session, user_id: int, reason: str = "") -> None:
        """Add user to blacklist"""
        try:
            from database.models import Blacklist
            existing = db_session.query(Blacklist).filter(
                Blacklist.telegram_id == user_id
            ).first()
            
            if not existing:
                blacklist_entry = Blacklist(
                    telegram_id=user_id,
                    reason=reason,
                    added_by="spam_detector"
                )
                db_session.add(blacklist_entry)
                db_session.commit()
                logger.info(f"User {user_id} added to blacklist")
        except Exception as e:
            logger.error(f"Error adding user to blacklist: {e}")

    def add_user_to_whitelist(self, db_session, user_id: int, reason: str = "") -> None:
        """Add user to whitelist"""
        try:
            from database.models import Whitelist
            existing = db_session.query(Whitelist).filter(
                Whitelist.telegram_id == user_id
            ).first()
            
            if not existing:
                whitelist_entry = Whitelist(
                    telegram_id=user_id,
                    reason=reason,
                    added_by="spam_detector"
                )
                db_session.add(whitelist_entry)
                db_session.commit()
                logger.info(f"User {user_id} added to whitelist")
        except Exception as e:
            logger.error(f"Error adding user to whitelist: {e}")

    def update_user_spam_score(self, db_session, user_id: int, spam_score: float) -> None:
        """Update user's spam score"""
        try:
            from database.models import User
            user = db_session.query(User).filter(User.telegram_id == user_id).first()
            if user:
                user.spam_score = spam_score
                user.updated_at = datetime.now()
                db_session.commit()
        except Exception as e:
            logger.error(f"Error updating spam score: {e}")

    def log_spam_report(self, db_session, user_id: int, message_text: str, 
                       spam_score: float, keywords_found: List[str], action_taken: str) -> None:
        """Log spam report to database"""
        try:
            from database.models import SpamReport
            report = SpamReport(
                user_id=user_id,
                message_text=message_text,
                spam_score=spam_score,
                keywords_found=", ".join(keywords_found),
                action_taken=action_taken
            )
            db_session.add(report)
            db_session.commit()
        except Exception as e:
            logger.error(f"Error logging spam report: {e}")

    def get_recent_spam_reports(self, db_session, limit: int = 10) -> List[Dict]:
        """Get recent spam reports"""
        try:
            from database.models import SpamReport
            reports = db_session.query(SpamReport).order_by(
                SpamReport.created_at.desc()
            ).limit(limit).all()
            
            return [
                {
                    'user_id': report.user_id,
                    'spam_score': report.spam_score,
                    'action_taken': report.action_taken,
                    'created_at': report.created_at.strftime('%Y-%m-%d %H:%M:%S')
                }
                for report in reports
            ]
        except Exception as e:
            logger.error(f"Error getting spam reports: {e}")
            return []

    def get_scare_sequence(self) -> str:
        """Get a random scare message"""
        scare_messages = [
            "🚨 **SPAM DETECTED**\n\nYour account has been flagged for automated behavior!",
            "⚠️ **SECURITY ALERT**\n\nMultiple violations detected. Account under review.",
            "🚫 **ACCESS DENIED**\n\nSuspicious activity detected. Account temporarily suspended.",
            "💀 **FATAL ERROR**\n\nSpam protection activated. Account compromised.",
            "🔒 **LOCKDOWN MODE**\n\nAccount locked due to suspicious behavior patterns."
        ]
        return random.choice(scare_messages)

    async def _execute_fallback_scare_sequence(self, client, chat_id: int, user_id: int, message_text: str) -> None:
        """Fallback scare sequence if psychological warfare fails"""
        try:
            logger.info(f"Executing fallback scare sequence for user {user_id}")
            
            # Simple but effective fallback
            fallback_messages = [
                "🚨 **SYSTEM ALERT**\n\n`Spam detection activated`\n`User flagged for suspicious activity`",
                "⚠️ **WARNING**\n\n`Your account has been flagged`\n`Further violations will result in permanent ban`",
                "🔒 **SECURITY PROTOCOL**\n\n`Access restricted`\n`Monitoring active`",
                "💀 **FINAL NOTICE**\n\n`Cease all spam activities`\n`Or face permanent termination`"
            ]
            
            for message in fallback_messages:
                await client.send_message(chat_id, message, parse_mode='markdown')
                await asyncio.sleep(2)
                
        except Exception as e:
            logger.error(f"Error in fallback scare sequence: {e}")
