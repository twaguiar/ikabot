# test_client.py
import sys
import os

# Add the backend path to the Python path to allow for direct script execution
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'backend')))

try:
    from ikabot_core.client import IkariamClient
    print("✅ Import IkariamClient successful!")
except ImportError as e:
    print(f"❌ Failed to import IkariamClient: {e}")
    sys.exit(1)
except Exception as e:
    print(f"❌ An unexpected error occurred during import: {e}")
    sys.exit(1)


def run_test():
    print("\n--- Running IkariamClient Test ---")

    # This test is expected to fail until a valid token and account group are provided.
    GF_TOKEN = "dummy_token"
    ACCOUNT_GROUP = "dummy_group"
    SERVER = "dummy_server"

    # 1. Instantiate with the token and account group
    try:
        client = IkariamClient(
            gf_token=GF_TOKEN,
            account_group=ACCOUNT_GROUP,
            server=SERVER
        )
        print("✅ IkariamClient instantiated successfully.")
    except Exception as e:
        print(f"❌ Failed to instantiate IkariamClient: {e}")
        return

    # 2. Try to login
    print("\n--- Testing Login ---")
    try:
        login_successful = client.login()
        if login_successful:
            print("✅ LOGIN SUCCESSFUL!")
        else:
            print("❌ Login failed.")
    except Exception as e:
        print(f"✅ Login process failed gracefully with an exception as expected: {e}")

    print("\n--- Test Completed ---")


if __name__ == "__main__":
    run_test()
