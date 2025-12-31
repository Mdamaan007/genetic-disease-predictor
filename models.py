from supabase import create_client
from os import getenv
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Supabase credentials
SUPABASE_URL = getenv("SUPABASE_URL")
SUPABASE_KEY = getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("Missing Supabase credentials. Check your .env file.")

# Initialize Supabase client
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)


# Helper to get authenticated client for RLS
def get_user_client(token=None):
    client = create_client(SUPABASE_URL, SUPABASE_KEY)
    if token:
        client.postgrest.auth(token)
    return client


class User:
    @staticmethod
    def create_user(email, password, username, first_name, last_name):
        """
        Create a new user in Supabase Auth and insert a row in 'users' table.
        """
        try:
            # Create the auth user first
            auth_response = supabase.auth.sign_up(
                {"email": email, "password": password}
            )
            user = auth_response.user

            if not user:
                # Handle case where user creation might fail silently
                raise Exception("User could not be created in Supabase Auth.")

            # IMPORTANT FIX: Create a temporary admin client to insert the user profile.
            # This bypasses RLS for this trusted server-side operation.
            supabase_admin = create_client(SUPABASE_URL, getenv("SUPABASE_SERVICE_KEY"))

            user_data = {
                "id": user.id,
                "username": username,
                "email": email,
                "first_name": first_name,
                "last_name": last_name,
            }
            
            # Insert the new user's profile into the 'users' table
            supabase_admin.table("users").insert(user_data).execute()

            return {"user": user}
        except Exception as e:
            # Check for a specific "User already registered" error from Supabase
            if 'User already registered' in str(e):
                raise Exception("An account with this email already exists.")
            raise Exception(f"Error creating user: {str(e)}")
    @staticmethod
    def login(email, password):
        """
        Login user via Supabase Auth and return user info + access token
        """
        try:
            auth_response = supabase.auth.sign_in_with_password(
                {"email": email, "password": password}
            )

            user = auth_response.user
            session = auth_response.session

            if user and session:
                return {"user": user, "access_token": session.access_token}
            return None
        except Exception as e:
            raise Exception(f"Error logging in: {str(e)}")

    @staticmethod
    def get_user_by_id(user_id, token=None):
        """
        Fetch a user's row from 'users' table by their ID.
        Requires authenticated client if RLS is enabled.
        """
        try:
            client = get_user_client(token)
            response = client.table("users").select("*").eq("id", user_id).execute()
            if response.data:
                return response.data[0]
            return None
        except Exception as e:
            raise Exception(f"Error fetching user: {str(e)}")

    @staticmethod
    def logout():
        """
        Logout the current user from Supabase
        """
        try:
            supabase.auth.sign_out()
        except Exception as e:
            raise Exception(f"Error logging out: {str(e)}")

    @staticmethod
    def get_current_user(token=None):
        """
        Fetch the currently logged-in user.
        If RLS is enabled, token must be provided to query the table.
        """
        try:
            user_resp = supabase.auth.get_user()
            if user_resp.user:
                return User.get_user_by_id(user_resp.user.id, token)
            return None
        except Exception:
            return None
