# Main.py - BLS Algeria Appointment Booking
import os
import sys

# Load .env if present
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

try:
    from Data import CONTACT_PHONE
except ImportError:
    from data import CONTACT_PHONE


def run_automation():
    """Run the real BLS Algeria web automation."""
    from bls_automation import run_automation as _run
    email = os.environ.get("BLS_EMAIL", "").strip()
    password = os.environ.get("BLS_PASSWORD", "").strip()
    if not email or not password:
        print("ERROR: Set BLS_EMAIL and BLS_PASSWORD (or add to .env file).")
        print("  Example: BLS_EMAIL=you@email.com BLS_PASSWORD=secret")
        return
    _run(email, password, continuous=True)


def run_demo():
    """Run the local demo booking system."""
    from booking import BookingSystem
    print("===================================")
    print(" BLS Appointment Booking (Demo)")
    print(" Contact: " + CONTACT_PHONE)
    print("===================================\n")
    system = BookingSystem()
    while True:
        print("\nMain Menu:")
        print("1. View available slots")
        print("2. Book an appointment")
        print("3. View my bookings")
        print("4. Cancel a booking")
        print("5. Exit")
        choice = input("Choose an option (1-5): ").strip()
        if choice == "1":
            system.show_available_slots()
        elif choice == "2":
            name = input("Enter full name: ").strip()
            email = input("Enter email: ").strip()
            phone = input("Enter phone number: ").strip()
            slot_id = input("Enter slot ID to book: ").strip()
            success, msg = system.create_booking(name, email, phone, slot_id)
            print(msg)
        elif choice == "3":
            phone = input("Enter phone number used to book: ").strip()
            system.show_bookings_for_phone(phone)
        elif choice == "4":
            booking_id = input("Enter booking ID to cancel: ").strip()
            success, msg = system.cancel_booking(booking_id)
            print(msg)
        elif choice == "5":
            print("Exiting. Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.")


def main():
    print("===================================")
    print(" BLS Algeria Appointment Booking")
    print(" https://algeria.blsspainglobal.com")
    print(" Contact: " + CONTACT_PHONE)
    print("===================================\n")

    if len(sys.argv) > 1 and sys.argv[1] == "--demo":
        run_demo()
        return

    print("1. Run BLS Algeria automation (real site)")
    print("2. Run local demo (no website)")
    choice = input("Choose (1 or 2): ").strip()

    if choice == "2":
        run_demo()
    else:
        run_automation()


if __name__ == "__main__":
    main()
