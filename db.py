"""
AjirBTP — Firebase Firestore Database Module
=============================================
Provides stateless service classes with full CRUD operations for every
Firestore collection used in the application.

Collections:
    users, equipment, customers, rentals, activities

Usage:
    from db import UserService, EquipmentService, ...
    user = UserService.get_user(uid)
"""

import firebase_admin
from firebase_admin import credentials, firestore, auth
from google.cloud.firestore_v1 import FieldFilter
from datetime import datetime
import bcrypt
import uuid


# ─── Firebase Initialisation ─────────────────────────────────────────────────

cred = credentials.Certificate("Serviceaccountkey.json")
firebase_admin.initialize_app(cred)
db = firestore.client()


#  1. UserService  —  Collection: users/{userId}

class UserService:
    """CRUD operations for the `users` collection."""

    COLLECTION = "users"

    # ── CREATE ────────────────────────────────────────────────────────────────
    @staticmethod
    def create_user(uid: str, full_name: str, business_name: str, email: str,
                    role: str = "", membership: str = "", photo_url: str = "") -> dict:
        """Create a new user document (keyed by Firebase Auth UID)."""
        data = {
            "uid": uid,
            "full_name": full_name,
            "business_name": business_name,
            "email": email,
            "role": role,
            "membership": membership,
            "photo_url": photo_url,
            "created_at": firestore.SERVER_TIMESTAMP,
            "updated_at": firestore.SERVER_TIMESTAMP,
        }
        db.collection(UserService.COLLECTION).document(uid).set(data)
        return data

    # ── READ (single) ─────────────────────────────────────────────────────────
    @staticmethod
    def get_user(uid: str) -> dict | None:
        """Return a single user by UID, or None if not found."""
        doc = db.collection(UserService.COLLECTION).document(uid).get()
        if doc.exists:
            return doc.to_dict()
        return None

    # ── READ (all) ────────────────────────────────────────────────────────────
    @staticmethod
    def get_all_users() -> list[dict]:
        """Return every user document."""
        docs = db.collection(UserService.COLLECTION).stream()
        return [doc.to_dict() for doc in docs]

    # ── UPDATE ────────────────────────────────────────────────────────────────
    @staticmethod
    def update_user(uid: str, **fields) -> bool:
        """Update one or more fields on a user document.

        Example:
            UserService.update_user(uid, full_name="New Name", role="Admin")
        """
        ref = db.collection(UserService.COLLECTION).document(uid)
        if not ref.get().exists:
            return False
        fields["updated_at"] = firestore.SERVER_TIMESTAMP
        ref.update(fields)
        return True

    # ── DELETE ────────────────────────────────────────────────────────────────
    @staticmethod
    def delete_user(uid: str) -> bool:
        """Delete a user document by UID."""
        ref = db.collection(UserService.COLLECTION).document(uid)
        if not ref.get().exists:
            return False
        ref.delete()
        return True



#  2. EquipmentService  —  Collection: equipment/{equipmentId}

class EquipmentService:
    """CRUD operations for the `equipment` collection."""

    COLLECTION = "equipment"

    # ── CREATE ────────────────────────────────────────────────────────────────
    @staticmethod
    def create_equipment(name: str, category: str, status: str,
                         price_per_day: float, units: int, owner_uid: str,
                         subtitle: str = "", deposit: float = 0,
                         condition: str = "Good", image: str = "") -> dict:
        """Add a new equipment item. Returns the created data dict (with id)."""
        data = {
            "name": name,
            "category": category,
            "subtitle": subtitle,
            "status": status,
            "price_per_day": price_per_day,
            "deposit": deposit,
            "units": units,
            "condition": condition,
            "image": image,
            "owner_uid": owner_uid,
            "created_at": firestore.SERVER_TIMESTAMP,
            "updated_at": firestore.SERVER_TIMESTAMP,
        }
        _, doc_ref = db.collection(EquipmentService.COLLECTION).add(data)
        data["id"] = doc_ref.id
        return data

    # ── READ (single) ─────────────────────────────────────────────────────────
    @staticmethod
    def get_equipment(equipment_id: str) -> dict | None:
        """Return a single equipment item by document ID."""
        doc = db.collection(EquipmentService.COLLECTION).document(equipment_id).get()
        if doc.exists:
            result = doc.to_dict()
            result["id"] = doc.id
            return result
        return None

    # ── READ (all) ────────────────────────────────────────────────────────────
    @staticmethod
    def get_all_equipment() -> list[dict]:
        """Return every equipment document."""
        docs = db.collection(EquipmentService.COLLECTION).stream()
        results = []
        for doc in docs:
            d = doc.to_dict()
            d["id"] = doc.id
            results.append(d)
        return results

    # ── READ (by owner) ──────────────────────────────────────────────────────
    @staticmethod
    def get_equipment_by_owner(owner_uid: str) -> list[dict]:
        """Return all equipment belonging to a specific user."""
        docs = (
            db.collection(EquipmentService.COLLECTION)
            .where(filter=FieldFilter("owner_uid", "==", owner_uid))
            .stream()
        )
        results = []
        for doc in docs:
            d = doc.to_dict()
            d["id"] = doc.id
            results.append(d)
        return results

    # ── UPDATE ────────────────────────────────────────────────────────────────
    @staticmethod
    def update_equipment(equipment_id: str, **fields) -> bool:
        """Update one or more fields on an equipment document.

        Example:
            EquipmentService.update_equipment(eid, status="Rented", units=2)
        """
        ref = db.collection(EquipmentService.COLLECTION).document(equipment_id)
        if not ref.get().exists:
            return False
        fields["updated_at"] = firestore.SERVER_TIMESTAMP
        ref.update(fields)
        return True

    # ── DELETE ────────────────────────────────────────────────────────────────
    @staticmethod
    def delete_equipment(equipment_id: str) -> bool:
        """Delete an equipment document."""
        ref = db.collection(EquipmentService.COLLECTION).document(equipment_id)
        if not ref.get().exists:
            return False
        ref.delete()
        return True


#  3. CustomerService  —  Collection: customers/{customerId}

class CustomerService:
    """CRUD operations for the `customers` collection."""

    COLLECTION = "customers"

    # ── CREATE ────────────────────────────────────────────────────────────────
    @staticmethod
    def create_customer(full_name: str, owner_uid: str,
                        company_name: str = "", phone: str = "",
                        email: str = "", contact_title: str = "",
                        initials: str = "", avatar: str = "",
                        status: str = "good_standing",
                        active_rentals: int = 0, overdue_amount: float = 0,
                        address: dict | None = None) -> dict:
        """Add a new customer. Returns the created data dict (with id)."""
        data = {
            "full_name": full_name,
            "company_name": company_name,
            "phone": phone,
            "email": email,
            "contact_title": contact_title,
            "initials": initials or _make_initials(full_name, company_name),
            "avatar": avatar,
            "status": status,
            "active_rentals": active_rentals,
            "overdue_amount": overdue_amount,
            "last_rental_date": None,
            "address": address or {},
            "owner_uid": owner_uid,
            "created_at": firestore.SERVER_TIMESTAMP,
            "updated_at": firestore.SERVER_TIMESTAMP,
        }
        _, doc_ref = db.collection(CustomerService.COLLECTION).add(data)
        data["id"] = doc_ref.id
        return data

    # ── READ (single) ─────────────────────────────────────────────────────────
    @staticmethod
    def get_customer(customer_id: str) -> dict | None:
        """Return a single customer by document ID."""
        doc = db.collection(CustomerService.COLLECTION).document(customer_id).get()
        if doc.exists:
            result = doc.to_dict()
            result["id"] = doc.id
            return result
        return None

    # ── READ (all) ────────────────────────────────────────────────────────────
    @staticmethod
    def get_all_customers() -> list[dict]:
        """Return every customer document."""
        docs = db.collection(CustomerService.COLLECTION).stream()
        results = []
        for doc in docs:
            d = doc.to_dict()
            d["id"] = doc.id
            results.append(d)
        return results

    # ── READ (by owner) ──────────────────────────────────────────────────────
    @staticmethod
    def get_customers_by_owner(owner_uid: str) -> list[dict]:
        """Return all customers belonging to a specific user."""
        docs = (
            db.collection(CustomerService.COLLECTION)
            .where(filter=FieldFilter("owner_uid", "==", owner_uid))
            .stream()
        )
        results = []
        for doc in docs:
            d = doc.to_dict()
            d["id"] = doc.id
            results.append(d)
        return results

    # ── UPDATE ────────────────────────────────────────────────────────────────
    @staticmethod
    def update_customer(customer_id: str, **fields) -> bool:
        """Update one or more fields on a customer document.

        Example:
            CustomerService.update_customer(cid, status="overdue", overdue_amount=500)
        """
        ref = db.collection(CustomerService.COLLECTION).document(customer_id)
        if not ref.get().exists:
            return False
        fields["updated_at"] = firestore.SERVER_TIMESTAMP
        ref.update(fields)
        return True

    # ── DELETE ────────────────────────────────────────────────────────────────
    @staticmethod
    def delete_customer(customer_id: str) -> bool:
        """Delete a customer document."""
        ref = db.collection(CustomerService.COLLECTION).document(customer_id)
        if not ref.get().exists:
            return False
        ref.delete()
        return True


#  4. RentalService  —  Collection: rentals/{rentalId}

class RentalService:
    """CRUD operations for the `rentals` collection."""

    COLLECTION = "rentals"

    # ── CREATE ────────────────────────────────────────────────────────────────
    @staticmethod
    def create_rental(rental_id: str, customer_id: str, customer_name: str,
                      equipment_ids: list[str], start_date: datetime,
                      end_date: datetime, days: int, daily_rate: float,
                      total: float, owner_uid: str,
                      equipment_names: list[str] | None = None,
                      deposit: float = 0, status: str = "Active",
                      section: str = "in_progress",
                      image: str = "") -> dict:
        """Create a new rental transaction. Returns the created data dict (with id)."""
        data = {
            "rental_id": rental_id,
            "customer_id": customer_id,
            "customer_name": customer_name,
            "equipment_ids": equipment_ids,
            "equipment_names": equipment_names or [],
            "start_date": start_date,
            "end_date": end_date,
            "days": days,
            "daily_rate": daily_rate,
            "deposit": deposit,
            "total": total,
            "status": status,
            "section": section,
            "image": image,
            "owner_uid": owner_uid,
            "created_at": firestore.SERVER_TIMESTAMP,
            "updated_at": firestore.SERVER_TIMESTAMP,
        }
        _, doc_ref = db.collection(RentalService.COLLECTION).add(data)
        data["id"] = doc_ref.id
        return data

    # ── READ (single) ─────────────────────────────────────────────────────────
    @staticmethod
    def get_rental(rental_doc_id: str) -> dict | None:
        """Return a single rental by Firestore document ID."""
        doc = db.collection(RentalService.COLLECTION).document(rental_doc_id).get()
        if doc.exists:
            result = doc.to_dict()
            result["id"] = doc.id
            return result
        return None

    # ── READ (all) ────────────────────────────────────────────────────────────
    @staticmethod
    def get_all_rentals() -> list[dict]:
        """Return every rental document."""
        docs = db.collection(RentalService.COLLECTION).stream()
        results = []
        for doc in docs:
            d = doc.to_dict()
            d["id"] = doc.id
            results.append(d)
        return results

    # ── READ (by owner) ──────────────────────────────────────────────────────
    @staticmethod
    def get_rentals_by_owner(owner_uid: str) -> list[dict]:
        """Return all rentals belonging to a specific user."""
        docs = (
            db.collection(RentalService.COLLECTION)
            .where(filter=FieldFilter("owner_uid", "==", owner_uid))
            .stream()
        )
        results = []
        for doc in docs:
            d = doc.to_dict()
            d["id"] = doc.id
            results.append(d)
        return results

    # ── READ (active / late) ─────────────────────────────────────────────────
    @staticmethod
    def get_active_rentals(owner_uid: str) -> list[dict]:
        """Return rentals with status 'Active' or 'Late' for a given owner."""
        docs = (
            db.collection(RentalService.COLLECTION)
            .where(filter=FieldFilter("owner_uid", "==", owner_uid))
            .where(filter=FieldFilter("status", "in", ["Active", "Late"]))
            .stream()
        )
        results = []
        for doc in docs:
            d = doc.to_dict()
            d["id"] = doc.id
            results.append(d)
        return results

    # ── UPDATE ────────────────────────────────────────────────────────────────
    @staticmethod
    def update_rental(rental_doc_id: str, **fields) -> bool:
        """Update one or more fields on a rental document.

        Example:
            RentalService.update_rental(rid, status="Completed")
        """
        ref = db.collection(RentalService.COLLECTION).document(rental_doc_id)
        if not ref.get().exists:
            return False
        fields["updated_at"] = firestore.SERVER_TIMESTAMP
        ref.update(fields)
        return True

    # ── DELETE ────────────────────────────────────────────────────────────────
    @staticmethod
    def delete_rental(rental_doc_id: str) -> bool:
        """Delete a rental document."""
        ref = db.collection(RentalService.COLLECTION).document(rental_doc_id)
        if not ref.get().exists:
            return False
        ref.delete()
        return True

#  5. ActivityService  —  Collection: activities/{activityId}

class ActivityService:
    """CRUD operations for the `activities` collection."""

    COLLECTION = "activities"

    # ── CREATE ────────────────────────────────────────────────────────────────
    @staticmethod
    def create_activity(activity_type: str, title: str, subtitle: str,
                        owner_uid: str, status: str | None = None) -> dict:
        """Log a new activity event. Returns the created data dict (with id)."""
        data = {
            "type": activity_type,
            "title": title,
            "subtitle": subtitle,
            "status": status,
            "timestamp": firestore.SERVER_TIMESTAMP,
            "owner_uid": owner_uid,
        }
        _, doc_ref = db.collection(ActivityService.COLLECTION).add(data)
        data["id"] = doc_ref.id
        return data

    # ── READ (single) ─────────────────────────────────────────────────────────
    @staticmethod
    def get_activity(activity_id: str) -> dict | None:
        """Return a single activity by document ID."""
        doc = db.collection(ActivityService.COLLECTION).document(activity_id).get()
        if doc.exists:
            result = doc.to_dict()
            result["id"] = doc.id
            return result
        return None

    # ── READ (all) ────────────────────────────────────────────────────────────
    @staticmethod
    def get_all_activities() -> list[dict]:
        """Return every activity document."""
        docs = db.collection(ActivityService.COLLECTION).stream()
        results = []
        for doc in docs:
            d = doc.to_dict()
            d["id"] = doc.id
            results.append(d)
        return results

    # ── READ (by owner — latest first) ───────────────────────────────────────
    @staticmethod
    def get_activities_by_owner(owner_uid: str, limit: int = 10) -> list[dict]:
        """Return the most recent activities for a given owner, ordered by timestamp DESC."""
        docs = (
            db.collection(ActivityService.COLLECTION)
            .where(filter=FieldFilter("owner_uid", "==", owner_uid))
            .order_by("timestamp", direction=firestore.Query.DESCENDING)
            .limit(limit)
            .stream()
        )
        results = []
        for doc in docs:
            d = doc.to_dict()
            d["id"] = doc.id
            results.append(d)
        return results

    # ── DELETE ────────────────────────────────────────────────────────────────
    @staticmethod
    def delete_activity(activity_id: str) -> bool:
        """Delete an activity document."""
        ref = db.collection(ActivityService.COLLECTION).document(activity_id)
        if not ref.get().exists:
            return False
        ref.delete()
        return True



#  6. AuthService  —  Custom Auth Logic


class AuthService:
    """Handles user authentication and registration with encrypted passwords."""
    
    @staticmethod
    def hash_password(password: str) -> str:
        """Hash a password using bcrypt."""
        # bcrypt.hashpw returns bytes, decode to store as string
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

    @staticmethod
    def check_password(password: str, hashed: str) -> bool:
        """Verify a password against a hash."""
        # Encode both to bytes for bcrypt.checkpw
        return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

    @staticmethod
    def register_user(email: str, password: str, full_name: str, 
                      business_name: str, role: str = "user") -> dict | None:
        """
        Register a new user with an encrypted password.
        Returns the user dict if successful, or None if email already exists.
        """
        # Check if email already exists
        users_ref = db.collection(UserService.COLLECTION)
        # Check for existing email
        docs = users_ref.where(filter=FieldFilter("email", "==", email)).limit(1).stream()
        # Stream is a generator, check if empty
        if any(docs):
            return None  # Email already exists

        # Generate new UID and hash password
        new_uid = str(uuid.uuid4())
        hashed_pw = AuthService.hash_password(password)
        
        # Create user data
        data = {
            "uid": new_uid,
            "full_name": full_name,
            "business_name": business_name,
            "email": email,
            "role": role,
            "password_hash": hashed_pw,
            "membership": "",
            "photo_url": "",
            "created_at": firestore.SERVER_TIMESTAMP,
            "updated_at": firestore.SERVER_TIMESTAMP,
        }
        
        # Save to Firestore
        db.collection(UserService.COLLECTION).document(new_uid).set(data)
        
        # Return data without password hash for safety
        response_data = data.copy()
        if "password_hash" in response_data:
            del response_data["password_hash"]
        return response_data

    @staticmethod
    def login_user(email: str, password: str) -> dict | None:
        """
        Authenticate a user.
        Returns user dict (without password_hash) if successful, None otherwise.
        """
        users_ref = db.collection(UserService.COLLECTION)
        docs = users_ref.where(filter=FieldFilter("email", "==", email)).limit(1).stream()
        
        # Get the first document from the stream
        user_doc = next(docs, None)
        
        if not user_doc:
            return None
            
        user_data = user_doc.to_dict()
        password_hash = user_data.get("password_hash")
        
        if not password_hash:
             return None
             
        try:
            if not AuthService.check_password(password, password_hash):
                return None
        except ValueError:
            # Handle invalid hash format if necessary
            return None
            
        # Login success
        response_data = user_data.copy()
        if "password_hash" in response_data:
            del response_data["password_hash"]
        return response_data


#  Helper Utilities


def _make_initials(full_name: str, company_name: str = "") -> str:
    """Generate 2-letter initials from the company name (preferred) or full name."""
    source = company_name if company_name else full_name
    parts = source.strip().split()
    if len(parts) >= 2:
        return (parts[0][0] + parts[1][0]).upper()
    elif parts:
        return parts[0][:2].upper()
    return "??"
