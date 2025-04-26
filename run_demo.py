#!/usr/bin/env python3
"""
Demo script for the Emergency Medicine Scraper

This script demonstrates the functionality of the scraper with a simplified example
that doesn't require all dependencies to be installed.
"""
import os
import sys
import logging
import json
from datetime import datetime
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Sample article data
SAMPLE_ARTICLES = [
    {
        "title": "New Guidelines for Sepsis Management in the ED",
        "url": "https://example.com/sepsis-guidelines",
        "content": """
        Sepsis remains a significant cause of mortality in emergency departments worldwide.
        The new guidelines emphasize early recognition using qSOFA criteria and rapid administration
        of broad-spectrum antibiotics within one hour of recognition. Fluid resuscitation should be
        guided by frequent reassessment of hemodynamic status. Vasopressors are recommended if
        patients remain hypotensive despite adequate fluid resuscitation. The guidelines also
        recommend obtaining blood cultures before antibiotic administration but not delaying
        antibiotics if cultures cannot be obtained promptly. Lactate clearance should be monitored
        as a marker of resuscitation adequacy. Implementation of these guidelines has been shown
        to reduce mortality by up to 20% in observational studies.
        """,
        "date": datetime.now(),
        "author": "Dr. Smith et al.",
        "source": "Journal of Emergency Medicine",
        "category": "journal"
    },
    {
        "title": "Point-of-Care Ultrasound for Cardiac Evaluation",
        "url": "https://example.com/pocus-cardiac",
        "content": """
        Point-of-care ultrasound (POCUS) has revolutionized emergency cardiac evaluation.
        This article reviews the RUSH protocol (Rapid Ultrasound for Shock and Hypotension)
        which evaluates the heart, inferior vena cava, and large vessels in critically ill patients.
        The parasternal long axis view allows assessment of left ventricular function, pericardial
        effusion, and right ventricular size. The subxiphoid view provides an alternative window
        for pericardial effusion. IVC assessment helps determine volume status, with a collapsible
        IVC suggesting hypovolemia. In trauma patients, the FAST exam should include cardiac views
        to assess for hemopericardium. Emergency physicians can achieve competency in basic cardiac
        POCUS after performing 30-50 supervised scans. Integration of POCUS into clinical decision-making
        has been shown to change management in up to 60% of critically ill patients.
        """,
        "date": datetime.now(),
        "author": "Dr. Johnson",
        "source": "Emergency Ultrasound Blog",
        "category": "blog"
    }
]

# Sample summaries
SAMPLE_SUMMARIES = {
    "https://example.com/sepsis-guidelines": 
        "New sepsis guidelines emphasize early recognition with qSOFA criteria and administration "
        "of broad-spectrum antibiotics within one hour. Fluid resuscitation should be guided by "
        "hemodynamic reassessment, with vasopressors for persistent hypotension. Blood cultures "
        "should be obtained before antibiotics when possible, and lactate clearance monitored. "
        "These guidelines have shown to reduce mortality by up to 20% in observational studies.",
    
    "https://example.com/pocus-cardiac":
        "Point-of-care ultrasound (POCUS) has transformed emergency cardiac evaluation. The RUSH "
        "protocol evaluates the heart, IVC, and large vessels in critically ill patients. Key views "
        "include parasternal long axis for LV function and pericardial effusion assessment, and "
        "subxiphoid view as an alternative window. IVC assessment helps determine volume status. "
        "Competency requires 30-50 supervised scans, and POCUS integration changes management in "
        "up to 60% of critically ill patients."
}

def generate_flashcards(articles, summaries):
    """Generate sample flashcards from the articles and summaries"""
    
    flashcards = []
    
    for article in articles:
        url = article["url"]
        title = article["title"]
        summary = summaries.get(url, "")
        
        # Create flashcards for this article
        cards = [
            {
                "front": f"What are the key points about {title.rstrip('?')}?",
                "back": summary,
                "source": f"{title} ({article['source']})",
                "date_added": datetime.now().strftime('%Y-%m-%d')
            }
        ]
        
        # Add specific question-answer pairs based on article content
        if "sepsis" in title.lower():
            cards.append({
                "front": "What is the recommended timing for antibiotic administration in sepsis?",
                "back": "Broad-spectrum antibiotics should be administered within one hour of sepsis recognition.",
                "source": f"{title} ({article['source']})",
                "date_added": datetime.now().strftime('%Y-%m-%d')
            })
            cards.append({
                "front": "What criteria are emphasized for early sepsis recognition?",
                "back": "qSOFA criteria are emphasized for early recognition of sepsis.",
                "source": f"{title} ({article['source']})",
                "date_added": datetime.now().strftime('%Y-%m-%d')
            })
        
        if "ultrasound" in title.lower() or "pocus" in title.lower():
            cards.append({
                "front": "What is the RUSH protocol used for?",
                "back": "The RUSH (Rapid Ultrasound for Shock and Hypotension) protocol evaluates the heart, inferior vena cava, and large vessels in critically ill patients.",
                "source": f"{title} ({article['source']})",
                "date_added": datetime.now().strftime('%Y-%m-%d')
            })
            cards.append({
                "front": "How many supervised scans are needed for basic cardiac POCUS competency?",
                "back": "Emergency physicians can achieve competency in basic cardiac POCUS after performing 30-50 supervised scans.",
                "source": f"{title} ({article['source']})",
                "date_added": datetime.now().strftime('%Y-%m-%d')
            })
        
        flashcards.extend(cards)
    
    return flashcards

def main():
    """Run the demo scraper"""
    print("\n===== Emergency Medicine Scraper Demo =====\n")
    
    # Create output directory
    output_dir = Path("anki_decks")
    output_dir.mkdir(exist_ok=True)
    
    print(f"Found {len(SAMPLE_ARTICLES)} sample articles:")
    for article in SAMPLE_ARTICLES:
        print(f"- {article['title']} ({article['source']})")
    
    print("\nGenerating summaries...")
    for url, summary in SAMPLE_SUMMARIES.items():
        article_title = next((a['title'] for a in SAMPLE_ARTICLES if a['url'] == url), "Unknown")
        print(f"- Summary for '{article_title}':")
        print(f"  {summary[:100]}...")
    
    print("\nGenerating flashcards...")
    flashcards = generate_flashcards(SAMPLE_ARTICLES, SAMPLE_SUMMARIES)
    print(f"Generated {len(flashcards)} flashcards")
    
    # Save flashcards to JSON file (in a real scenario, we'd create an Anki deck)
    output_file = output_dir / f"emergency_medicine_flashcards_{datetime.now().strftime('%Y%m%d')}.json"
    with open(output_file, 'w') as f:
        json.dump(flashcards, f, indent=2)
    
    print(f"\nSaved flashcards to {output_file}")
    print("\nIn the full implementation, these would be converted to an Anki .apkg file")
    print("that can be directly imported into Anki.")
    
    # Display sample flashcards
    print("\nSample flashcards:")
    for i, card in enumerate(flashcards[:3], 1):
        print(f"\nCard {i}:")
        print(f"Q: {card['front']}")
        print(f"A: {card['back'][:100]}...")
        print(f"Source: {card['source']}")
    
    print("\n===== Demo Complete =====")
    print("To run the full implementation with real-time scraping:")
    print("1. Install dependencies: pip install -r requirements.txt")
    print("2. Run the main script: python -m emergency_med_scraper.main --run-once")

if __name__ == "__main__":
    main()
