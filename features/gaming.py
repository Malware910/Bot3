#!/usr/bin/env python3
"""
Gaming Feature
Provides various mini-games and entertainment options
"""

import asyncio
import random
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import json

logger = logging.getLogger(__name__)

class GamingManager:
    def __init__(self):
        self.active_games = {}
        self.user_stats = {}
        self.game_history = {}
        self.leaderboards = {}
        
        # Game configurations
        self.games = {
            'rps': {
                'name': 'Rock Paper Scissors',
                'description': 'Classic rock, paper, scissors game',
                'commands': ['/rps', '/rock', '/paper', '/scissors'],
                'min_players': 1,
                'max_players': 2
            },
            'dice': {
                'name': 'Dice Roll',
                'description': 'Roll virtual dice',
                'commands': ['/dice', '/roll'],
                'min_players': 1,
                'max_players': 1
            },
            'number_guess': {
                'name': 'Number Guessing',
                'description': 'Guess the number between 1-100',
                'commands': ['/guess', '/number'],
                'min_players': 1,
                'max_players': 1
            },
            'word_game': {
                'name': 'Word Association',
                'description': 'Play word association games',
                'commands': ['/word', '/association'],
                'min_players': 1,
                'max_players': 1
            },
            'trivia': {
                'name': 'Trivia Quiz',
                'description': 'Answer trivia questions',
                'commands': ['/trivia', '/quiz'],
                'min_players': 1,
                'max_players': 1
            },
            'hangman': {
                'name': 'Hangman',
                'description': 'Classic hangman word game',
                'commands': ['/hangman', '/hang'],
                'min_players': 1,
                'max_players': 1
            }
        }
        
        # Trivia questions
        self.trivia_questions = [
            {
                'question': 'What is the capital of France?',
                'answer': 'paris',
                'category': 'geography',
                'difficulty': 'easy'
            },
            {
                'question': 'Which planet is known as the Red Planet?',
                'answer': 'mars',
                'category': 'science',
                'difficulty': 'easy'
            },
            {
                'question': 'What is the largest mammal in the world?',
                'answer': 'blue whale',
                'category': 'animals',
                'difficulty': 'medium'
            },
            {
                'question': 'Who painted the Mona Lisa?',
                'answer': 'leonardo da vinci',
                'category': 'art',
                'difficulty': 'medium'
            },
            {
                'question': 'What is the chemical symbol for gold?',
                'answer': 'au',
                'category': 'science',
                'difficulty': 'medium'
            },
            {
                'question': 'In which year did World War II end?',
                'answer': '1945',
                'category': 'history',
                'difficulty': 'medium'
            },
            {
                'question': 'What is the square root of 144?',
                'answer': '12',
                'category': 'math',
                'difficulty': 'easy'
            },
            {
                'question': 'Which programming language was created by Guido van Rossum?',
                'answer': 'python',
                'category': 'technology',
                'difficulty': 'medium'
            }
        ]
        
        # Word lists for games
        self.word_lists = {
            'easy': ['cat', 'dog', 'sun', 'moon', 'star', 'tree', 'book', 'food', 'home', 'work'],
            'medium': ['computer', 'telephone', 'elephant', 'mountain', 'ocean', 'universe', 'knowledge', 'adventure'],
            'hard': ['extraterrestrial', 'philosophical', 'revolutionary', 'technological', 'sophisticated']
        }
        
        # Word association prompts
        self.word_associations = [
            'What comes to mind when you think of "technology"?',
            'What word do you associate with "freedom"?',
            'What does "happiness" remind you of?',
            'What comes to mind when you hear "adventure"?',
            'What word do you associate with "success"?',
            'What does "nature" remind you of?',
            'What comes to mind when you think of "music"?',
            'What word do you associate with "friendship"?'
        ]

        # Game responses and messages
        self.game_responses = {
            'rps': {
                'win': [
                    "🎉 **You won!** I chose {bot_choice}. Great job!",
                    "🏆 **Victory!** I picked {bot_choice}. You're on fire!",
                    "🎊 **Winner!** I went with {bot_choice}. Amazing!",
                    "🌟 **You crushed it!** I chose {bot_choice}. Well played!",
                    "💫 **Success!** I picked {bot_choice}. You're unstoppable!",
                    "🚀 **You're the champion!** I chose {bot_choice}. Fantastic!"
                ],
                'lose': [
                    "😅 **I won!** I chose {bot_choice}. Better luck next time!",
                    "🤖 **Victory is mine!** I picked {bot_choice}. Try again!",
                    "🎯 **I got you!** I went with {bot_choice}. Nice try!",
                    "💪 **My win!** I chose {bot_choice}. Keep practicing!",
                    "🔥 **I'm on fire!** I picked {bot_choice}. Good effort!",
                    "⚡ **My victory!** I chose {bot_choice}. Don't give up!"
                ],
                'tie': [
                    "🤝 **It's a tie!** We both chose {choice}. Let's go again!",
                    "⚖️ **Draw!** We both picked {choice}. Rematch?",
                    "🔄 **Tied up!** We both chose {choice}. One more round!",
                    "🎭 **Even steven!** We both went with {choice}. Another try?",
                    "🤜🤛 **Deadlock!** We both chose {choice}. Break the tie!",
                    "⚔️ **Stalemate!** We both picked {choice}. Let's settle this!"
                ]
            },
            'dice': {
                'roll': [
                    "🎲 **You rolled a {result}!** That's your number!",
                    "🎯 **Dice result: {result}!** How's that for luck?",
                    "🎪 **Your roll: {result}!** The dice have spoken!",
                    "🎨 **Rolled a {result}!** That's your fate!",
                    "🎭 **Dice says: {result}!** What do you think?",
                    "🎪 **You got {result}!** The random gods favor you!"
                ]
            },
            'guess': {
                'too_high': [
                    "📈 **Too high!** Try a lower number. You're getting warmer!",
                    "⬆️ **Lower!** That's too high. Keep guessing!",
                    "🔺 **Down!** Your guess is too high. Try again!",
                    "📊 **High ball!** Go lower. You're close!",
                    "🎯 **Too big!** Think smaller. You've got this!",
                    "⬇️ **Lower number!** That's too high. Keep going!"
                ],
                'too_low': [
                    "📉 **Too low!** Try a higher number. You're getting closer!",
                    "⬇️ **Higher!** That's too low. Keep guessing!",
                    "🔻 **Up!** Your guess is too low. Try again!",
                    "📊 **Low ball!** Go higher. You're close!",
                    "🎯 **Too small!** Think bigger. You've got this!",
                    "⬆️ **Higher number!** That's too low. Keep going!"
                ],
                'correct': [
                    "🎉 **BINGO!** You got it! The number was {number}. Amazing!",
                    "🏆 **PERFECT!** You guessed {number} correctly! Fantastic!",
                    "🎊 **WINNER!** You found the number {number}! Brilliant!",
                    "🌟 **EXCELLENT!** You guessed {number} right! Outstanding!",
                    "💫 **SUCCESS!** You got {number}! You're incredible!",
                    "🚀 **CHAMPION!** You guessed {number} perfectly! Amazing!"
                ],
                'hint': [
                    "💡 **Hint:** The number is between {min} and {max}.",
                    "🔍 **Clue:** It's somewhere between {min} and {max}.",
                    "💭 **Tip:** Think of a number between {min} and {max}.",
                    "🎯 **Hint:** The answer is between {min} and {max}.",
                    "💡 **Clue:** Look for a number from {min} to {max}.",
                    "🔍 **Tip:** The number is in the {min}-{max} range."
                ]
            },
            'word': {
                'associations': [
                    "�� **Word Association:** {word} makes me think of {association}",
                    "🧠 **Brain Connection:** {word} → {association}",
                    "🔗 **Linked Thought:** {word} connects to {association}",
                    "💡 **Mental Jump:** {word} brings to mind {association}",
                    "🎯 **Quick Think:** {word} → {association}",
                    "⚡ **Instant Link:** {word} makes me think {association}"
                ],
                'challenge': [
                    "🎯 **Challenge:** What does '{word}' make you think of?",
                    "🧠 **Brain Teaser:** What's your first thought for '{word}'?",
                    "💭 **Word Game:** What comes to mind when you hear '{word}'?",
                    "🔍 **Mental Exercise:** What does '{word}' remind you of?",
                    "🎪 **Quick Think:** What's your association with '{word}'?",
                    "⚡ **Speed Round:** What does '{word}' mean to you?"
                ]
            },
            'trivia': {
                'question': [
                    "🧠 **Trivia Time:** {question}",
                    "🎯 **Brain Teaser:** {question}",
                    "💡 **Knowledge Check:** {question}",
                    "🎪 **Quiz Time:** {question}",
                    "🔍 **Test Your Knowledge:** {question}",
                    "⚡ **Quick Quiz:** {question}"
                ],
                'correct': [
                    "🎉 **CORRECT!** {answer} is right! You're brilliant!",
                    "🏆 **PERFECT!** {answer} is the answer! Amazing knowledge!",
                    "🎊 **RIGHT!** {answer} is correct! You're a genius!",
                    "🌟 **EXCELLENT!** {answer} is the right answer! Outstanding!",
                    "💫 **SUCCESS!** {answer} is correct! You're incredible!",
                    "🚀 **CHAMPION!** {answer} is right! You're unstoppable!"
                ],
                'incorrect': [
                    "😅 **Wrong!** The correct answer is: {correct_answer}",
                    "🤖 **Not quite!** The right answer is: {correct_answer}",
                    "🎯 **Close!** The correct answer is: {correct_answer}",
                    "💡 **Good try!** The answer is: {correct_answer}",
                    "🎪 **Nice attempt!** The correct answer is: {correct_answer}",
                    "🔍 **Almost!** The right answer is: {correct_answer}"
                ]
            },
            'hangman': {
                'display': [
                    "🎭 **Hangman:** Word: {display} | Lives: {lives} | Guessed: {guessed}",
                    "🎪 **Word Game:** {display} | Lives: {lives} | Letters: {guessed}",
                    "🎯 **Letter Guess:** {display} | Lives: {lives} | Used: {guessed}",
                    "🎨 **Word Puzzle:** {display} | Lives: {lives} | Tried: {guessed}",
                    "🎭 **Letter Game:** {display} | Lives: {lives} | Guessed: {guessed}",
                    "🎪 **Word Challenge:** {display} | Lives: {lives} | Letters: {guessed}"
                ],
                'correct_guess': [
                    "🎉 **Great guess!** '{letter}' is in the word!",
                    "🏆 **Perfect!** '{letter}' is correct!",
                    "🎊 **Excellent!** '{letter}' is in there!",
                    "🌟 **Brilliant!** '{letter}' is right!",
                    "💫 **Amazing!** '{letter}' is in the word!",
                    "🚀 **Fantastic!** '{letter}' is correct!"
                ],
                'incorrect_guess': [
                    "😅 **Wrong letter!** '{letter}' is not in the word.",
                    "🤖 **Not there!** '{letter}' is incorrect.",
                    "🎯 **Miss!** '{letter}' is not in the word.",
                    "💡 **Try again!** '{letter}' is wrong.",
                    "🎪 **Nope!** '{letter}' is not in there.",
                    "🔍 **Incorrect!** '{letter}' is not the word."
                ],
                'win': [
                    "🎉 **YOU WON!** You guessed '{word}' correctly! Amazing!",
                    "🏆 **VICTORY!** You solved '{word}'! Fantastic!",
                    "🎊 **SUCCESS!** You got '{word}'! Brilliant!",
                    "🌟 **CHAMPION!** You guessed '{word}'! Outstanding!",
                    "💫 **PERFECT!** You solved '{word}'! Incredible!",
                    "🚀 **WINNER!** You got '{word}'! Unstoppable!"
                ],
                'lose': [
                    "😅 **GAME OVER!** The word was '{word}'. Better luck next time!",
                    "🤖 **YOU LOST!** The word was '{word}'. Try again!",
                    "🎯 **DEFEAT!** The word was '{word}'. Keep practicing!",
                    "💡 **GAME OVER!** The word was '{word}'. Don't give up!",
                    "🎪 **LOSS!** The word was '{word}'. Try again!",
                    "🔍 **FAILED!** The word was '{word}'. Keep trying!"
                ]
            }
        }

    def get_available_games(self) -> Dict:
        """Get list of available games"""
        return self.games

    def get_game_info(self, game_id: str) -> Optional[Dict]:
        """Get information about a specific game"""
        return self.games.get(game_id)

    async def start_game(self, game_id: str, user_id: int, chat_id: int) -> str:
        """Start a new game"""
        if game_id not in self.games:
            return "❌ Game not found. Use /games to see available games."
        
        game_info = self.games[game_id]
        
        # Check if user is already in a game
        if user_id in self.active_games:
            return "❌ You're already in a game. Finish it first!"
        
        # Initialize game state
        game_state = {
            'game_id': game_id,
            'user_id': user_id,
            'chat_id': chat_id,
            'start_time': datetime.now(),
            'state': 'active',
            'data': {}
        }
        
        # Initialize game-specific data
        if game_id == 'number_guess':
            game_state['data'] = {
                'number': random.randint(1, 100),
                'attempts': 0,
                'max_attempts': 10,
                'hints_given': 0
            }
        elif game_id == 'hangman':
            word_list = self.word_lists['medium']
            word = random.choice(word_list)
            game_state['data'] = {
                'word': word,
                'guessed_letters': set(),
                'wrong_guesses': 0,
                'max_wrong': 6,
                'display': ['_' if c.isalpha() else c for c in word]
            }
        
        self.active_games[user_id] = game_state
        
        # Return game start message
        if game_id == 'number_guess':
            return f"🎯 **Number Guessing Game Started!**\n\nI'm thinking of a number between 1 and 100.\nYou have 10 attempts to guess it!\n\nType a number to start guessing!"
        elif game_id == 'hangman':
            word = game_state['data']['word']
            display = ' '.join(game_state['data']['display'])
            return f"🎭 **Hangman Game Started!**\n\nWord: {display}\n\nGuess a letter or the whole word!\nYou have 6 wrong guesses allowed."
        else:
            return f"🎮 **{game_info['name']} Started!**\n\n{game_info['description']}\n\nUse the appropriate commands to play!"

    async def play_rps(self, user_id: int, choice: str) -> str:
        """Play Rock Paper Scissors"""
        choices = ['rock', 'paper', 'scissors']
        choice = choice.lower()
        
        if choice not in choices:
            return "❌ Invalid choice! Use: rock, paper, or scissors"
        
        # Bot's choice
        bot_choice = random.choice(choices)
        
        # Determine winner
        if choice == bot_choice:
            result = "🤝 It's a tie!"
        elif (
            (choice == 'rock' and bot_choice == 'scissors') or
            (choice == 'paper' and bot_choice == 'rock') or
            (choice == 'scissors' and bot_choice == 'paper')
        ):
            result = "🎉 You win!"
            self.update_user_stats(user_id, 'rps', 'win')
        else:
            result = "😔 You lose!"
            self.update_user_stats(user_id, 'rps', 'loss')
        
        # Emoji mapping
        emoji_map = {'rock': '🪨', 'paper': '📄', 'scissors': '✂️'}
        
        return f"🎮 **Rock Paper Scissors**\n\nYou: {emoji_map[choice]} {choice.title()}\nBot: {emoji_map[bot_choice]} {bot_choice.title()}\n\n{result}"

    async def roll_dice(self, user_id: int, sides: int = 6) -> str:
        """Roll virtual dice"""
        if sides < 2 or sides > 100:
            return "❌ Invalid dice sides! Use 2-100 sides."
        
        result = random.randint(1, sides)
        self.update_user_stats(user_id, 'dice', 'roll')
        
        return f"🎲 **Dice Roll**\n\nRolling a {sides}-sided die...\n\n🎯 **Result: {result}**"

    async def play_number_guess(self, user_id: int, guess: str) -> str:
        """Play number guessing game"""
        if user_id not in self.active_games:
            return "❌ No active number guessing game. Start one with /guess"
        
        game_state = self.active_games[user_id]
        if game_state['game_id'] != 'number_guess':
            return "❌ You're not in a number guessing game."
        
        try:
            guess_num = int(guess)
        except ValueError:
            return "❌ Please enter a valid number!"
        
        game_data = game_state['data']
        game_data['attempts'] += 1
        
        if guess_num == game_data['number']:
            # Win!
            attempts = game_data['attempts']
            self.update_user_stats(user_id, 'number_guess', 'win')
            del self.active_games[user_id]
            
            return f"🎉 **Congratulations! You won!**\n\nYou guessed the number {game_data['number']} in {attempts} attempts!"
        
        elif game_data['attempts'] >= game_data['max_attempts']:
            # Lose
            self.update_user_stats(user_id, 'number_guess', 'loss')
            correct_number = game_data['number']
            del self.active_games[user_id]
            
            return f"😔 **Game Over!**\n\nYou ran out of attempts. The number was {correct_number}."
        
        else:
            # Give hint
            remaining = game_data['max_attempts'] - game_data['attempts']
            if guess_num < game_data['number']:
                hint = "📈 Too low! Try a higher number."
            else:
                hint = "📉 Too high! Try a lower number."
            
            return f"🎯 **Guess #{game_data['attempts']}**\n\nYour guess: {guess_num}\n{hint}\n\nAttempts remaining: {remaining}"

    async def play_word_association(self, user_id: int, word: str = None) -> str:
        """Play word association game"""
        if word:
            # User provided a word, give association
            associations = [
                f"Interesting! '{word}' makes me think of...",
                f"When I hear '{word}', I think of...",
                f"'{word}' reminds me of...",
                f"'{word}' is associated with..."
            ]
            
            # Generate a creative association
            creative_responses = [
                f"🌱 growth and new beginnings",
                f"🚀 innovation and progress",
                f"💡 creativity and inspiration",
                f"🌟 hope and possibilities",
                f"🎯 focus and determination",
                f"🌈 diversity and inclusion",
                f"⚡ energy and excitement",
                f"🕊️ peace and tranquility"
            ]
            
            response = f"💭 **Word Association**\n\nYou said: '{word}'\n\n{random.choice(associations)}\n{random.choice(creative_responses)}"
            self.update_user_stats(user_id, 'word_game', 'play')
            return response
        else:
            # Give user a prompt
            prompt = random.choice(self.word_associations)
            return f"💭 **Word Association Game**\n\n{prompt}\n\nReply with a word that comes to mind!"

    async def play_trivia(self, user_id: int, answer: str = None) -> str:
        """Play trivia game"""
        if user_id not in self.active_games:
            # Start new trivia game
            question_data = random.choice(self.trivia_questions)
            game_state = {
                'game_id': 'trivia',
                'user_id': user_id,
                'start_time': datetime.now(),
                'state': 'active',
                'data': {
                    'question': question_data['question'],
                    'answer': question_data['answer'],
                    'category': question_data['category'],
                    'difficulty': question_data['difficulty']
                }
            }
            self.active_games[user_id] = game_state
            
            return f"🧠 **Trivia Question**\n\nCategory: {question_data['category'].title()}\nDifficulty: {question_data['difficulty'].title()}\n\n❓ {question_data['question']}\n\nType your answer!"
        
        else:
            # Check answer
            game_state = self.active_games[user_id]
            if game_state['game_id'] != 'trivia':
                return "❌ You're not in a trivia game."
            
            game_data = game_state['data']
            user_answer = answer.lower().strip()
            correct_answer = game_data['answer']
            
            if user_answer == correct_answer:
                self.update_user_stats(user_id, 'trivia', 'win')
                del self.active_games[user_id]
                return f"🎉 **Correct!**\n\nGreat job! You got the answer right!\n\n💡 **Answer:** {correct_answer.title()}"
            else:
                self.update_user_stats(user_id, 'trivia', 'loss')
                del self.active_games[user_id]
                return f"😔 **Incorrect!**\n\nThe correct answer was: **{correct_answer.title()}**\n\nBetter luck next time!"

    async def play_hangman(self, user_id: int, guess: str) -> str:
        """Play hangman game"""
        if user_id not in self.active_games:
            return "❌ No active hangman game. Start one with /hangman"
        
        game_state = self.active_games[user_id]
        if game_state['game_id'] != 'hangman':
            return "❌ You're not in a hangman game."
        
        game_data = game_state['data']
        word = game_data['word']
        guess = guess.lower()
        
        # Check if it's a word guess
        if len(guess) > 1:
            if guess == word:
                # Win!
                self.update_user_stats(user_id, 'hangman', 'win')
                del self.active_games[user_id]
                return f"🎉 **Congratulations! You won!**\n\nThe word was: **{word.title()}**"
            else:
                game_data['wrong_guesses'] += 1
                if game_data['wrong_guesses'] >= game_data['max_wrong']:
                    # Lose
                    self.update_user_stats(user_id, 'hangman', 'loss')
                    del self.active_games[user_id]
                    return f"😔 **Game Over!**\n\nThe word was: **{word.title()}**\n\n💀 You've been hanged!"
                else:
                    remaining = game_data['max_wrong'] - game_data['wrong_guesses']
                    return f"❌ Wrong word! You have {remaining} wrong guesses left."
        
        # Single letter guess
        if len(guess) != 1 or not guess.isalpha():
            return "❌ Please guess a single letter or the whole word!"
        
        if guess in game_data['guessed_letters']:
            return "❌ You already guessed that letter!"
        
        game_data['guessed_letters'].add(guess)
        
        # Update display
        display = []
        for char in word:
            if char in game_data['guessed_letters']:
                display.append(char)
            elif char.isalpha():
                display.append('_')
            else:
                display.append(char)
        
        game_data['display'] = display
        
        # Check if letter is in word
        if guess in word:
            # Check if word is complete
            if '_' not in display:
                # Win!
                self.update_user_stats(user_id, 'hangman', 'win')
                del self.active_games[user_id]
                return f"🎉 **Congratulations! You won!**\n\nThe word was: **{word.title()}**"
            else:
                return f"✅ **Correct!**\n\nWord: {' '.join(display)}\n\nKeep guessing!"
        else:
            game_data['wrong_guesses'] += 1
            if game_data['wrong_guesses'] >= game_data['max_wrong']:
                # Lose
                self.update_user_stats(user_id, 'hangman', 'loss')
                del self.active_games[user_id]
                return f"😔 **Game Over!**\n\nThe word was: **{word.title()}**\n\n💀 You've been hanged!"
            else:
                remaining = game_data['max_wrong'] - game_data['wrong_guesses']
                return f"❌ Wrong letter! You have {remaining} wrong guesses left.\n\nWord: {' '.join(display)}"

    def update_user_stats(self, user_id: int, game: str, result: str):
        """Update user gaming statistics"""
        if user_id not in self.user_stats:
            self.user_stats[user_id] = {
                'total_games': 0,
                'wins': 0,
                'losses': 0,
                'games': {}
            }
        
        stats = self.user_stats[user_id]
        stats['total_games'] += 1
        
        if result == 'win':
            stats['wins'] += 1
        elif result in ['loss', 'lose']:
            stats['losses'] += 1
        
        if game not in stats['games']:
            stats['games'][game] = {'played': 0, 'won': 0, 'lost': 0}
        
        game_stats = stats['games'][game]
        game_stats['played'] += 1
        
        if result == 'win':
            game_stats['won'] += 1
        elif result in ['loss', 'lose']:
            game_stats['lost'] += 1

    def get_user_stats(self, user_id: int) -> Dict:
        """Get user gaming statistics"""
        if user_id not in self.user_stats:
            return {
                'total_games': 0,
                'wins': 0,
                'losses': 0,
                'win_rate': 0,
                'games': {}
            }
        
        stats = self.user_stats[user_id]
        win_rate = (stats['wins'] / stats['total_games'] * 100) if stats['total_games'] > 0 else 0
        
        return {
            'total_games': stats['total_games'],
            'wins': stats['wins'],
            'losses': stats['losses'],
            'win_rate': round(win_rate, 1),
            'games': stats['games']
        }

    def get_leaderboard(self, game: str = None) -> List[Dict]:
        """Get leaderboard for games"""
        leaderboard = []
        
        for user_id, stats in self.user_stats.items():
            if game:
                if game in stats['games']:
                    game_stats = stats['games'][game]
                    leaderboard.append({
                        'user_id': user_id,
                        'games_played': game_stats['played'],
                        'wins': game_stats['won'],
                        'win_rate': (game_stats['won'] / game_stats['played'] * 100) if game_stats['played'] > 0 else 0
                    })
            else:
                win_rate = (stats['wins'] / stats['total_games'] * 100) if stats['total_games'] > 0 else 0
                leaderboard.append({
                    'user_id': user_id,
                    'total_games': stats['total_games'],
                    'wins': stats['wins'],
                    'win_rate': round(win_rate, 1)
                })
        
        # Sort by win rate (descending)
        leaderboard.sort(key=lambda x: x['win_rate'], reverse=True)
        return leaderboard[:10]  # Top 10

    def end_game(self, user_id: int) -> str:
        """End user's active game"""
        if user_id not in self.active_games:
            return "❌ You're not in any active game."
        
        game_state = self.active_games[user_id]
        game_name = self.games[game_state['game_id']]['name']
        del self.active_games[user_id]
        
        return f"🏁 **Game Ended**\n\n{game_name} has been ended. Start a new game anytime!"

    def get_active_game(self, user_id: int) -> Optional[Dict]:
        """Get user's active game"""
        return self.active_games.get(user_id)
