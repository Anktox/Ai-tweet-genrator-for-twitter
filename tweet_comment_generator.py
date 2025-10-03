#!/usr/bin/env python3
"""
Twitter Post Comment Generator
This script takes a tweet context, uses Exa API to collect data, 
and generates 20 different comments using Gemini API.
"""

import os
import sys
import json
import random
import requests
from typing import List, Dict, Any
import time
from exa_py import Exa
from dotenv import load_dotenv
from google import genai
import tkinter as tk
from tkinter import scrolledtext, messagebox, ttk
import pyperclip

class TweetCommentGenerator:
    def __init__(self):
        # Load environment variables from .env file
        load_dotenv()
        
        self.exa_api_key = os.getenv('EXA_API_KEY')
        self.google_api_keys = os.getenv('GOOGLE_API_KEYS', '').split(',')
        self.google_api_keys = [key.strip() for key in self.google_api_keys if key.strip()]
        
        if not self.exa_api_key:
            print("❌ EXA_API_KEY not found in environment variables")
            sys.exit(1)
        
        if not self.google_api_keys or not self.google_api_keys[0]:
            print("❌ GOOGLE_API_KEYS not found in environment variables")
            sys.exit(1)
        
        # Initialize Exa client
        self.exa = Exa(self.exa_api_key)
        
        # Initialize Gemini client with first API key
        self.gemini_client = genai.Client(api_key=self.google_api_keys[0])
    
    def get_current_api_key(self, index: int = 0) -> str:
        """Get a specific Google API key from the list by index"""
        if index < len(self.google_api_keys):
            return self.google_api_keys[index]
        return self.google_api_keys[0]  # Fallback to first key
    
    def search_with_exa(self, query: str) -> Dict[str, Any]:
        """Search for data using Exa API with official SDK"""
        print(f"🔍 Searching for data on: {query}")
        
        try:
            # Use the official Exa SDK for better reliability with Twitter focus
            result = self.exa.search_and_contents(
                query,
                type="auto",
                text=True,
                num_results=10,
                use_autoprompt=True,
                include_domains=["twitter.com", "x.com"],  # Focus primarily on Twitter/X
                start_crawl_date="2024-01-01"
            )
            
            # Convert Exa result to our expected format
            formatted_results = []
            for item in result.results:
                formatted_results.append({
                    "title": getattr(item, 'title', 'No title'),
                    "text": getattr(item, 'text', 'No content'),
                    "url": getattr(item, 'url', 'No URL'),
                    "published_date": getattr(item, 'published_date', 'No date')
                })
            
            return {"results": formatted_results}
            
        except Exception as e:
            print(f"❌ Error searching with Exa: {e}")
            return {"results": []}
    
    def generate_comments_with_gemini(self, tweet_context: str, search_data: Dict[str, Any]) -> List[str]:
        """Generate 20 different comments using Gemini API with official SDK and smart fallback"""
        print("🤖 Generating comments with Gemini...")
        
        # Prepare context from search results
        context_info = ""
        if search_data.get("results"):
            for i, result in enumerate(search_data["results"][:5], 1):
                context_info += f"{i}. {result.get('title', 'No title')}\n"
                context_info += f"   {result.get('text', 'No content')[:200]}...\n\n"
        else:
            # Fallback: No search data available
            context_info = "No additional context data available. Generate comments based solely on the tweet content."
        
        # Check for mentions and hashtags in the tweet
        has_hashtags = '#' in tweet_context
        has_mentions = '@' in tweet_context
        
        # Extract mentions and hashtags from the original tweet
        import re
        mentions = re.findall(r'@\w+', tweet_context)
        hashtags = re.findall(r'#\w+', tweet_context)
        
        mention_hashtag_instruction = ""
        if mentions or hashtags:
            mention_hashtag_instruction = f"\nIMPORTANT: The original tweet contains:\n"
            if mentions:
                mention_hashtag_instruction += f"- Mentions: {', '.join(mentions)}\n"
            if hashtags:
                mention_hashtag_instruction += f"- Hashtags: {', '.join(hashtags)}\n"
            mention_hashtag_instruction += "Make sure to include relevant mentions and hashtags in your comments where appropriate. Use the same mentions and hashtags from the original tweet or related ones."
        
        # Create prompt for Gemini with fallback handling
        if search_data.get("results"):
            # With search data
            prompt = f"""
You are a social media expert. Based on the following tweet context and relevant data, generate 20 different, engaging, and varied comments that people might post in response to this tweet.

Tweet Context: {tweet_context}

Relevant Data:
{context_info}

Generate 20 different comments that are:
- Diverse in tone (supportive, critical, humorous, analytical, etc.)
- Varied in length (short, medium, long)
- Different perspectives and viewpoints
- Engaging and likely to spark discussion
- Appropriate for social media{mention_hashtag_instruction}

Format each comment on a new line starting with "Comment X:" where X is the number (1-20).

Example format:
Comment 1: [Your first comment here]
Comment 2: [Your second comment here]
...and so on for all 20 comments.
"""
        else:
            # Fallback: No search data - rely on tweet content only
            prompt = f"""
You are a social media expert. Based on the following tweet context, generate 20 different, engaging, and varied comments that people might post in response to this tweet.

Tweet Context: {tweet_context}

Generate 20 different comments that are:
- Diverse in tone (supportive, critical, humorous, analytical, etc.)
- Varied in length (short, medium, long)
- Different perspectives and viewpoints
- Engaging and likely to spark discussion
- Appropriate for social media{mention_hashtag_instruction}

Format each comment on a new line starting with "Comment X:" where X is the number (1-20).

Example format:
Comment 1: [Your first comment here]
Comment 2: [Your second comment here]
...and so on for all 20 comments.
"""
        
        # Try API keys sequentially using official Gemini SDK
        for attempt in range(len(self.google_api_keys)):
            api_key = self.get_current_api_key(attempt)
            try:
                print(f"🔄 Using API key {attempt + 1}/{len(self.google_api_keys)}")
                
                # Create new client with current API key
                current_client = genai.Client(api_key=api_key)
                
                # Generate content using official SDK
                response = current_client.models.generate_content(
                    model="gemini-2.0-flash-exp",
                    contents=prompt,
                    config={
                        "temperature": 0.8,
                        "top_k": 40,
                        "top_p": 0.95,
                        "max_output_tokens": 2048
                    }
                )
                
                if response.text:
                    print(f"✅ Successfully generated comments with API key {attempt + 1}")
                    return self.parse_comments(response.text)
                else:
                    print(f"⚠️ No content generated with API key {attempt + 1}")
                    continue
                    
            except Exception as e:
                error_msg = str(e)
                if "429" in error_msg or "rate limit" in error_msg.lower():
                    print(f"⚠️ Rate limit on API key {attempt + 1}, trying next key...")
                elif "403" in error_msg or "quota" in error_msg.lower():
                    print(f"⚠️ Quota exceeded on API key {attempt + 1}, trying next key...")
                else:
                    print(f"⚠️ API key {attempt + 1} failed: {e}")
                
                if attempt < len(self.google_api_keys) - 1:
                    print("🔄 Trying next API key...")
                    time.sleep(2)
                    continue
                else:
                    print("❌ All API keys failed")
                    return []
        
        return []
    
    def parse_comments(self, content: str) -> List[str]:
        """Parse the generated comments from Gemini response"""
        comments = []
        lines = content.split('\n')
        
        for line in lines:
            line = line.strip()
            if line.startswith('Comment ') and ':' in line:
                comment = line.split(':', 1)[1].strip()
                if comment:
                    comments.append(comment)
        
        return comments[:20]  # Ensure we only return 20 comments
    
    def display_comments_in_dialog(self, comments: List[str]):
        """Display comments in a beautiful dialog box with copy buttons"""
        if not comments:
            messagebox.showerror("Error", "No comments were generated")
            return
        
        # Create results window
        results_window = tk.Tk()
        results_window.title("📝 Generated Comments")
        results_window.geometry("800x600")
        results_window.resizable(True, True)
        
        # Center the window
        results_window.eval('tk::PlaceWindow . center')
        
        # Create main frame with padding
        main_frame = tk.Frame(results_window, padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Header frame with title and close button
        header_frame = tk.Frame(main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Title
        title_label = tk.Label(header_frame, text="📝 Generated Comments for Your Tweet", 
                              font=("Arial", 16, "bold"), fg="#1DA1F2")
        title_label.pack(side=tk.LEFT)
        
        # Close button at top right
        close_btn = tk.Button(header_frame, text="✅ Close", 
                             command=results_window.destroy,
                             bg="#6c757d", fg="white", 
                             font=("Arial", 10, "bold"),
                             padx=15, pady=5)
        close_btn.pack(side=tk.RIGHT)
        
        # Create scrollable frame for comments
        canvas = tk.Canvas(main_frame, bg="white")
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="white")
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Add each comment with copy button
        for i, comment in enumerate(comments, 1):
            # Comment frame
            comment_frame = tk.Frame(scrollable_frame, bg="#f8f9fa", relief="solid", bd=1)
            comment_frame.pack(fill=tk.X, padx=10, pady=5)
            
            # Comment number and text
            header_frame = tk.Frame(comment_frame, bg="#f8f9fa")
            header_frame.pack(fill=tk.X, padx=10, pady=(10, 5))
            
            number_label = tk.Label(header_frame, text=f"Comment {i}:", 
                                   font=("Arial", 10, "bold"), fg="#495057", bg="#f8f9fa")
            number_label.pack(anchor="w")
            
            # Comment text
            text_label = tk.Label(comment_frame, text=comment, 
                                font=("Arial", 11), fg="#212529", 
                                bg="#f8f9fa", wraplength=700, justify="left")
            text_label.pack(fill=tk.X, padx=10, pady=(0, 10))
            
            # Copy button
            copy_btn = tk.Button(comment_frame, text="📋 Copy", 
                               command=lambda c=comment: self.copy_to_clipboard(c),
                               bg="#28a745", fg="white", 
                               font=("Arial", 9, "bold"),
                               padx=15, pady=5)
            copy_btn.pack(pady=(0, 10))
        
        # Pack canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Bind mousewheel to canvas
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        # Start the results window
        results_window.mainloop()
    
    def copy_to_clipboard(self, text: str):
        """Copy text to clipboard silently"""
        try:
            pyperclip.copy(text)
            # No popup - just copy silently
        except Exception as e:
            messagebox.showerror("Error", f"Failed to copy: {e}")
    
    def display_comments(self, comments: List[str]):
        """Display comments in a user-friendly format"""
        if not comments:
            print("❌ No comments were generated")
            return
        
        print("\n" + "="*80)
        print("📝 GENERATED COMMENTS FOR YOUR TWEET")
        print("="*80)
        print()
        
        for i, comment in enumerate(comments, 1):
            print(f"{comment}")
            print()  # Add extra space between comments for easy copying
        
        print(f"✅ Generated {len(comments)} comments successfully!")
        print("💡 You can copy any comment by selecting the text above.")
    
    def get_tweet_from_dialog(self):
        """Open a dialog box to get tweet context"""
        root = tk.Tk()
        root.title("🐦 Twitter Comment Generator")
        root.geometry("600x400")
        root.resizable(True, True)
        
        # Center the window
        root.eval('tk::PlaceWindow . center')
        
        # Create main frame
        main_frame = tk.Frame(root, padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title_label = tk.Label(main_frame, text="🐦 Twitter Comment Generator", 
                              font=("Arial", 16, "bold"), fg="#1DA1F2")
        title_label.pack(pady=(0, 10))
        
        # Instructions
        instruction_label = tk.Label(main_frame, 
                                    text="Paste your tweet below (supports multi-line tweets):", 
                                    font=("Arial", 10))
        instruction_label.pack(pady=(0, 10))
        
        # Text area for tweet input
        text_area = scrolledtext.ScrolledText(main_frame, 
                                            height=12, 
                                            width=70, 
                                            font=("Arial", 10),
                                            wrap=tk.WORD)
        text_area.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        text_area.focus()
        
        # Button frame
        button_frame = tk.Frame(main_frame)
        button_frame.pack(fill=tk.X)
        
        # Variables to store result
        result = {'tweet': None, 'cancelled': False}
        
        def on_generate():
            tweet = text_area.get("1.0", tk.END).strip()
            if not tweet:
                messagebox.showwarning("Warning", "Please enter a tweet!")
                return
            result['tweet'] = tweet
            root.destroy()
        
        def on_cancel():
            result['cancelled'] = True
            root.destroy()
        
        # Buttons
        generate_btn = tk.Button(button_frame, text="🚀 Generate Comments", 
                               command=on_generate, 
                               bg="#1DA1F2", fg="white", 
                               font=("Arial", 10, "bold"),
                               padx=20, pady=5)
        generate_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        cancel_btn = tk.Button(button_frame, text="❌ Cancel", 
                              command=on_cancel, 
                              bg="#6c757d", fg="white", 
                              font=("Arial", 10),
                              padx=20, pady=5)
        cancel_btn.pack(side=tk.LEFT)
        
        # Bind Enter key to generate
        root.bind('<Return>', lambda e: on_generate())
        
        # Start the dialog
        root.mainloop()
        
        return result['tweet'] if not result['cancelled'] else None

    def run(self):
        """Main execution function"""
        print("🐦 Twitter Post Comment Generator")
        print("=" * 50)
        print()
        
        # Get tweet context from dialog
        print("Opening tweet input dialog...")
        tweet_context = self.get_tweet_from_dialog()
        
        if not tweet_context:
            print("❌ No tweet context provided. Exiting.")
            return
        
        print(f"\n📝 Tweet Context:")
        print("-" * 40)
        print(tweet_context)
        print("-" * 40)
        print()
        
        # Search for relevant data
        search_data = self.search_with_exa(tweet_context)
        
        if not search_data.get("results"):
            print("⚠️ No search results found from Exa, but continuing with comment generation using tweet context only...")
        
        # Generate comments (with or without search data)
        comments = self.generate_comments_with_gemini(tweet_context, search_data)
        
        # Display results in dialog box
        self.display_comments_in_dialog(comments)

def main():
    """Main entry point"""
    try:
        generator = TweetCommentGenerator()
        generator.run()
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
    except Exception as e:
        print(f"\n❌ An error occurred: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
