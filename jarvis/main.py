import sys
import time
from jarvis.core.brain import JarvisBrain
from jarvis.core.voice import VoiceEngine

def banner():
    print("=" * 65)
    print("   🤖 JONI - AUTONOMOUS AI DESKTOP AGENT")
    print("   Status: ONLINE & FULLY OPERATIONAL")
    print("=" * 65)
    print("Commands examples:")
    print(" - 'open chrome' / 'open youtube' / 'open quotex'")
    print(" - 'screenshot' (takes screen capture)")
    print(" - 'system status' (checks CPU/RAM/Battery)")
    print(" - 'forex status' or 'price eurusd'")
    print(" - 'post to facebook <message>'")
    print(" - 'telegram <message>'")
    print(" - Ask any question or command!")
    print(" - Type 'exit' to quit.")
    print("=" * 65 + "\n")

def main():
    brain = JarvisBrain()
    voice = VoiceEngine()

    banner()
    voice.speak("Joni is online and ready for your command, sir.")

    while True:
        try:
            user_input = input("👤 You (Enter command): ").strip()
            if not user_input:
                continue

            if user_input.lower() in ["exit", "quit", "bondho"]:
                print("🤖 JONI: Shutting down systems. Goodbye!")
                voice.speak("Shutting down systems. Goodbye!")
                break

            print(f"⚙️ [JONI Thinking]: '{user_input}'...")
            result = brain.think_and_act(user_input)
            print(f"\n🤖 JONI:\n{result}\n")
            
            # Speak first line / summary via voice
            speakable_text = result.split("\n")[0][:120]
            voice.speak(speakable_text)

        except KeyboardInterrupt:
            print("\nShutting down JONI...")
            break
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    main()
