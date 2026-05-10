#!/usr/bin/env python3
"""
Comprehensive backend API test for Socratic platform
Tests all endpoints: auth, posts, voting, comments, admin
"""

import requests
import json
import sys
import re

# Base URL from environment
BASE_URL = "https://shadow-voices-1.preview.emergentagent.com/api"
ADMIN_SECRET = "socratic_admin_master_2025"

# Test state
alice_token = None
alice_user = None
bob_token = None
bob_user = None
admin_token = None
admin_user = None
alice_post_id = None
alice_post_id_2 = None
comment_id = None

def log_test(name, passed, details=""):
    """Log test result"""
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"{status}: {name}")
    if details:
        print(f"   {details}")
    return passed

def test_auth_signup_valid():
    """Test signup with valid .edu email"""
    global alice_token, alice_user
    try:
        resp = requests.post(f"{BASE_URL}/auth/signup", json={
            "email": "alice@mit.edu",
            "password": "testpass123"
        }, timeout=10)
        
        if resp.status_code != 200:
            return log_test("Auth: Signup with valid .edu", False, f"Expected 200, got {resp.status_code}: {resp.text}")
        
        data = resp.json()
        if "token" not in data or "user" not in data:
            return log_test("Auth: Signup with valid .edu", False, f"Missing token or user in response: {data}")
        
        alice_token = data["token"]
        alice_user = data["user"]
        
        # Verify anon name format: ^[A-Z][a-z]+[A-Z][a-z]+\d{1,2}$
        anon_name = alice_user.get("anonName", "")
        if not re.match(r'^[A-Z][a-z]+[A-Z][a-z]+\d{1,2}$', anon_name):
            return log_test("Auth: Signup with valid .edu", False, f"Invalid anonName format: {anon_name}")
        
        return log_test("Auth: Signup with valid .edu", True, f"Token received, anonName: {anon_name}")
    except Exception as e:
        return log_test("Auth: Signup with valid .edu", False, f"Exception: {str(e)}")

def test_auth_signup_duplicate():
    """Test signup with duplicate email"""
    try:
        resp = requests.post(f"{BASE_URL}/auth/signup", json={
            "email": "alice@mit.edu",
            "password": "testpass123"
        }, timeout=10)
        
        if resp.status_code != 400:
            return log_test("Auth: Signup duplicate email", False, f"Expected 400, got {resp.status_code}")
        
        data = resp.json()
        if "error" not in data or "already exists" not in data["error"].lower():
            return log_test("Auth: Signup duplicate email", False, f"Expected 'already exists' error, got: {data}")
        
        return log_test("Auth: Signup duplicate email", True, "Correctly rejected duplicate")
    except Exception as e:
        return log_test("Auth: Signup duplicate email", False, f"Exception: {str(e)}")

def test_auth_signup_non_edu():
    """Test signup with non-.edu email"""
    try:
        resp = requests.post(f"{BASE_URL}/auth/signup", json={
            "email": "bob@gmail.com",
            "password": "testpass123"
        }, timeout=10)
        
        if resp.status_code != 400:
            return log_test("Auth: Signup non-.edu email", False, f"Expected 400, got {resp.status_code}")
        
        data = resp.json()
        if "error" not in data or ".edu" not in data["error"].lower():
            return log_test("Auth: Signup non-.edu email", False, f"Expected '.edu' error, got: {data}")
        
        return log_test("Auth: Signup non-.edu email", True, "Correctly rejected non-.edu")
    except Exception as e:
        return log_test("Auth: Signup non-.edu email", False, f"Exception: {str(e)}")

def test_auth_signup_ac_in():
    """Test signup with .ac.in email"""
    try:
        resp = requests.post(f"{BASE_URL}/auth/signup", json={
            "email": "test@iitb.ac.in",
            "password": "testpass123"
        }, timeout=10)
        
        if resp.status_code != 400:
            return log_test("Auth: Signup .ac.in email", False, f"Expected 400, got {resp.status_code}")
        
        data = resp.json()
        if "error" not in data:
            return log_test("Auth: Signup .ac.in email", False, f"Expected error, got: {data}")
        
        return log_test("Auth: Signup .ac.in email", True, "Correctly rejected .ac.in")
    except Exception as e:
        return log_test("Auth: Signup .ac.in email", False, f"Exception: {str(e)}")

def test_auth_signup_short_password():
    """Test signup with short password"""
    try:
        resp = requests.post(f"{BASE_URL}/auth/signup", json={
            "email": "test@yale.edu",
            "password": "123"
        }, timeout=10)
        
        if resp.status_code != 400:
            return log_test("Auth: Signup short password", False, f"Expected 400, got {resp.status_code}")
        
        data = resp.json()
        if "error" not in data:
            return log_test("Auth: Signup short password", False, f"Expected error, got: {data}")
        
        return log_test("Auth: Signup short password", True, "Correctly rejected short password")
    except Exception as e:
        return log_test("Auth: Signup short password", False, f"Exception: {str(e)}")

def test_auth_login_correct():
    """Test login with correct credentials"""
    try:
        resp = requests.post(f"{BASE_URL}/auth/login", json={
            "email": "alice@mit.edu",
            "password": "testpass123"
        }, timeout=10)
        
        if resp.status_code != 200:
            return log_test("Auth: Login correct credentials", False, f"Expected 200, got {resp.status_code}: {resp.text}")
        
        data = resp.json()
        if "token" not in data:
            return log_test("Auth: Login correct credentials", False, f"Missing token in response: {data}")
        
        return log_test("Auth: Login correct credentials", True, "Token received")
    except Exception as e:
        return log_test("Auth: Login correct credentials", False, f"Exception: {str(e)}")

def test_auth_login_wrong_password():
    """Test login with wrong password"""
    try:
        resp = requests.post(f"{BASE_URL}/auth/login", json={
            "email": "alice@mit.edu",
            "password": "wrongpassword"
        }, timeout=10)
        
        if resp.status_code != 401:
            return log_test("Auth: Login wrong password", False, f"Expected 401, got {resp.status_code}")
        
        return log_test("Auth: Login wrong password", True, "Correctly rejected wrong password")
    except Exception as e:
        return log_test("Auth: Login wrong password", False, f"Exception: {str(e)}")

def test_auth_me():
    """Test GET /auth/me with token"""
    try:
        resp = requests.get(f"{BASE_URL}/auth/me", headers={
            "Authorization": f"Bearer {alice_token}"
        }, timeout=10)
        
        if resp.status_code != 200:
            return log_test("Auth: GET /auth/me", False, f"Expected 200, got {resp.status_code}: {resp.text}")
        
        data = resp.json()
        if "user" not in data:
            return log_test("Auth: GET /auth/me", False, f"Missing user in response: {data}")
        
        return log_test("Auth: GET /auth/me", True, f"User: {data['user'].get('anonName')}")
    except Exception as e:
        return log_test("Auth: GET /auth/me", False, f"Exception: {str(e)}")

def test_communities():
    """Test GET /communities"""
    try:
        resp = requests.get(f"{BASE_URL}/communities", timeout=10)
        
        if resp.status_code != 200:
            return log_test("Communities: GET /communities", False, f"Expected 200, got {resp.status_code}")
        
        data = resp.json()
        if "communities" not in data:
            return log_test("Communities: GET /communities", False, f"Missing communities in response: {data}")
        
        if len(data["communities"]) != 8:
            return log_test("Communities: GET /communities", False, f"Expected 8 communities, got {len(data['communities'])}")
        
        return log_test("Communities: GET /communities", True, f"8 communities returned")
    except Exception as e:
        return log_test("Communities: GET /communities", False, f"Exception: {str(e)}")

def test_posts_create_with_auth():
    """Test POST /posts with auth"""
    global alice_post_id
    try:
        resp = requests.post(f"{BASE_URL}/posts", json={
            "title": "Hello world",
            "content": "first post",
            "community": "cse",
            "tags": ["intro"]
        }, headers={
            "Authorization": f"Bearer {alice_token}"
        }, timeout=10)
        
        if resp.status_code != 200:
            return log_test("Posts: Create with auth", False, f"Expected 200, got {resp.status_code}: {resp.text}")
        
        data = resp.json()
        if "post" not in data:
            return log_test("Posts: Create with auth", False, f"Missing post in response: {data}")
        
        post = data["post"]
        alice_post_id = post.get("id")
        
        if post.get("score") != 0:
            return log_test("Posts: Create with auth", False, f"Expected score=0, got {post.get('score')}")
        
        if post.get("authorName") != alice_user.get("anonName"):
            return log_test("Posts: Create with auth", False, f"Expected authorName={alice_user.get('anonName')}, got {post.get('authorName')}")
        
        return log_test("Posts: Create with auth", True, f"Post created with id: {alice_post_id}")
    except Exception as e:
        return log_test("Posts: Create with auth", False, f"Exception: {str(e)}")

def test_posts_create_without_auth():
    """Test POST /posts without auth"""
    try:
        resp = requests.post(f"{BASE_URL}/posts", json={
            "title": "Test post",
            "content": "test",
            "community": "cse"
        }, timeout=10)
        
        if resp.status_code != 401:
            return log_test("Posts: Create without auth", False, f"Expected 401, got {resp.status_code}")
        
        return log_test("Posts: Create without auth", True, "Correctly rejected unauthorized")
    except Exception as e:
        return log_test("Posts: Create without auth", False, f"Exception: {str(e)}")

def test_posts_create_empty_title():
    """Test POST /posts with empty title"""
    try:
        resp = requests.post(f"{BASE_URL}/posts", json={
            "title": "",
            "content": "test",
            "community": "cse"
        }, headers={
            "Authorization": f"Bearer {alice_token}"
        }, timeout=10)
        
        if resp.status_code != 400:
            return log_test("Posts: Create with empty title", False, f"Expected 400, got {resp.status_code}")
        
        return log_test("Posts: Create with empty title", True, "Correctly rejected empty title")
    except Exception as e:
        return log_test("Posts: Create with empty title", False, f"Exception: {str(e)}")

def test_posts_get():
    """Test GET /posts"""
    try:
        resp = requests.get(f"{BASE_URL}/posts", timeout=10)
        
        if resp.status_code != 200:
            return log_test("Posts: GET /posts", False, f"Expected 200, got {resp.status_code}")
        
        data = resp.json()
        if "posts" not in data:
            return log_test("Posts: GET /posts", False, f"Missing posts in response: {data}")
        
        # Check if our post is in the list
        found = any(p.get("id") == alice_post_id for p in data["posts"])
        if not found:
            return log_test("Posts: GET /posts", False, f"Created post not found in list")
        
        return log_test("Posts: GET /posts", True, f"{len(data['posts'])} posts returned")
    except Exception as e:
        return log_test("Posts: GET /posts", False, f"Exception: {str(e)}")

def test_posts_filter_community():
    """Test GET /posts?community=cse"""
    try:
        resp = requests.get(f"{BASE_URL}/posts?community=cse", timeout=10)
        
        if resp.status_code != 200:
            return log_test("Posts: Filter by community", False, f"Expected 200, got {resp.status_code}")
        
        data = resp.json()
        if "posts" not in data:
            return log_test("Posts: Filter by community", False, f"Missing posts in response: {data}")
        
        # All posts should be from cse community
        non_cse = [p for p in data["posts"] if p.get("community") != "cse"]
        if non_cse:
            return log_test("Posts: Filter by community", False, f"Found non-cse posts: {non_cse}")
        
        return log_test("Posts: Filter by community", True, f"Filtered correctly")
    except Exception as e:
        return log_test("Posts: Filter by community", False, f"Exception: {str(e)}")

def test_posts_search():
    """Test GET /posts?search=Hello"""
    try:
        resp = requests.get(f"{BASE_URL}/posts?search=Hello", timeout=10)
        
        if resp.status_code != 200:
            return log_test("Posts: Search", False, f"Expected 200, got {resp.status_code}")
        
        data = resp.json()
        if "posts" not in data:
            return log_test("Posts: Search", False, f"Missing posts in response: {data}")
        
        # Should find our "Hello world" post
        found = any(p.get("id") == alice_post_id for p in data["posts"])
        if not found:
            return log_test("Posts: Search", False, f"Search didn't find 'Hello world' post")
        
        return log_test("Posts: Search", True, f"Search found post")
    except Exception as e:
        return log_test("Posts: Search", False, f"Exception: {str(e)}")

def test_posts_sort():
    """Test GET /posts with different sort options"""
    try:
        for sort in ["top", "hot", "new"]:
            resp = requests.get(f"{BASE_URL}/posts?sort={sort}", timeout=10)
            if resp.status_code != 200:
                return log_test(f"Posts: Sort by {sort}", False, f"Expected 200, got {resp.status_code}")
        
        return log_test("Posts: Sort options", True, "All sort options work")
    except Exception as e:
        return log_test("Posts: Sort options", False, f"Exception: {str(e)}")

def test_create_bob_user():
    """Create bob@stanford.edu user for voting tests"""
    global bob_token, bob_user
    try:
        resp = requests.post(f"{BASE_URL}/auth/signup", json={
            "email": "bob@stanford.edu",
            "password": "bobpass123"
        }, timeout=10)
        
        if resp.status_code != 200:
            return log_test("Voting: Create bob user", False, f"Expected 200, got {resp.status_code}: {resp.text}")
        
        data = resp.json()
        bob_token = data["token"]
        bob_user = data["user"]
        
        return log_test("Voting: Create bob user", True, f"Bob created: {bob_user.get('anonName')}")
    except Exception as e:
        return log_test("Voting: Create bob user", False, f"Exception: {str(e)}")

def test_vote_upvote():
    """Test POST /posts/:id/vote with value=1"""
    try:
        resp = requests.post(f"{BASE_URL}/posts/{alice_post_id}/vote", json={
            "value": 1
        }, headers={
            "Authorization": f"Bearer {bob_token}"
        }, timeout=10)
        
        if resp.status_code != 200:
            return log_test("Voting: Upvote", False, f"Expected 200, got {resp.status_code}: {resp.text}")
        
        data = resp.json()
        if "post" not in data:
            return log_test("Voting: Upvote", False, f"Missing post in response: {data}")
        
        post = data["post"]
        if post.get("score") != 1:
            return log_test("Voting: Upvote", False, f"Expected score=1, got {post.get('score')}")
        
        if post.get("upvotes") != 1:
            return log_test("Voting: Upvote", False, f"Expected upvotes=1, got {post.get('upvotes')}")
        
        if post.get("myVote") != 1:
            return log_test("Voting: Upvote", False, f"Expected myVote=1, got {post.get('myVote')}")
        
        return log_test("Voting: Upvote", True, f"Score: {post.get('score')}, upvotes: {post.get('upvotes')}")
    except Exception as e:
        return log_test("Voting: Upvote", False, f"Exception: {str(e)}")

def test_vote_downvote():
    """Test POST /posts/:id/vote with value=-1"""
    try:
        resp = requests.post(f"{BASE_URL}/posts/{alice_post_id}/vote", json={
            "value": -1
        }, headers={
            "Authorization": f"Bearer {bob_token}"
        }, timeout=10)
        
        if resp.status_code != 200:
            return log_test("Voting: Downvote", False, f"Expected 200, got {resp.status_code}: {resp.text}")
        
        data = resp.json()
        post = data["post"]
        
        if post.get("score") != -1:
            return log_test("Voting: Downvote", False, f"Expected score=-1, got {post.get('score')}")
        
        if post.get("downvotes") != 1:
            return log_test("Voting: Downvote", False, f"Expected downvotes=1, got {post.get('downvotes')}")
        
        return log_test("Voting: Downvote", True, f"Score: {post.get('score')}, downvotes: {post.get('downvotes')}")
    except Exception as e:
        return log_test("Voting: Downvote", False, f"Exception: {str(e)}")

def test_vote_clear():
    """Test POST /posts/:id/vote with value=0"""
    try:
        resp = requests.post(f"{BASE_URL}/posts/{alice_post_id}/vote", json={
            "value": 0
        }, headers={
            "Authorization": f"Bearer {bob_token}"
        }, timeout=10)
        
        if resp.status_code != 200:
            return log_test("Voting: Clear vote", False, f"Expected 200, got {resp.status_code}: {resp.text}")
        
        data = resp.json()
        post = data["post"]
        
        if post.get("score") != 0:
            return log_test("Voting: Clear vote", False, f"Expected score=0, got {post.get('score')}")
        
        return log_test("Voting: Clear vote", True, f"Vote cleared, score: {post.get('score')}")
    except Exception as e:
        return log_test("Voting: Clear vote", False, f"Exception: {str(e)}")

def test_comments_create():
    """Test POST /posts/:id/comments"""
    global comment_id
    try:
        resp = requests.post(f"{BASE_URL}/posts/{alice_post_id}/comments", json={
            "content": "first comment"
        }, headers={
            "Authorization": f"Bearer {bob_token}"
        }, timeout=10)
        
        if resp.status_code != 200:
            return log_test("Comments: Create comment", False, f"Expected 200, got {resp.status_code}: {resp.text}")
        
        data = resp.json()
        if "comment" not in data:
            return log_test("Comments: Create comment", False, f"Missing comment in response: {data}")
        
        comment_id = data["comment"].get("id")
        return log_test("Comments: Create comment", True, f"Comment created: {comment_id}")
    except Exception as e:
        return log_test("Comments: Create comment", False, f"Exception: {str(e)}")

def test_comments_create_nested():
    """Test POST /posts/:id/comments with parentId"""
    try:
        resp = requests.post(f"{BASE_URL}/posts/{alice_post_id}/comments", json={
            "content": "reply to first comment",
            "parentId": comment_id
        }, headers={
            "Authorization": f"Bearer {alice_token}"
        }, timeout=10)
        
        if resp.status_code != 200:
            return log_test("Comments: Create nested comment", False, f"Expected 200, got {resp.status_code}: {resp.text}")
        
        data = resp.json()
        if "comment" not in data:
            return log_test("Comments: Create nested comment", False, f"Missing comment in response: {data}")
        
        comment = data["comment"]
        if comment.get("parentId") != comment_id:
            return log_test("Comments: Create nested comment", False, f"Expected parentId={comment_id}, got {comment.get('parentId')}")
        
        return log_test("Comments: Create nested comment", True, f"Nested comment created")
    except Exception as e:
        return log_test("Comments: Create nested comment", False, f"Exception: {str(e)}")

def test_comments_get():
    """Test GET /posts/:id/comments"""
    try:
        resp = requests.get(f"{BASE_URL}/posts/{alice_post_id}/comments", timeout=10)
        
        if resp.status_code != 200:
            return log_test("Comments: GET comments", False, f"Expected 200, got {resp.status_code}")
        
        data = resp.json()
        if "comments" not in data:
            return log_test("Comments: GET comments", False, f"Missing comments in response: {data}")
        
        if len(data["comments"]) < 2:
            return log_test("Comments: GET comments", False, f"Expected at least 2 comments, got {len(data['comments'])}")
        
        return log_test("Comments: GET comments", True, f"{len(data['comments'])} comments returned")
    except Exception as e:
        return log_test("Comments: GET comments", False, f"Exception: {str(e)}")

def test_comments_count_in_posts():
    """Test that commentCount is reflected in posts"""
    try:
        resp = requests.get(f"{BASE_URL}/posts/{alice_post_id}", timeout=10)
        
        if resp.status_code != 200:
            return log_test("Comments: commentCount in posts", False, f"Expected 200, got {resp.status_code}")
        
        data = resp.json()
        post = data.get("post")
        
        if post.get("commentCount") < 2:
            return log_test("Comments: commentCount in posts", False, f"Expected commentCount >= 2, got {post.get('commentCount')}")
        
        return log_test("Comments: commentCount in posts", True, f"commentCount: {post.get('commentCount')}")
    except Exception as e:
        return log_test("Comments: commentCount in posts", False, f"Exception: {str(e)}")

def test_delete_forbidden():
    """Test DELETE /posts/:id with wrong user"""
    try:
        resp = requests.delete(f"{BASE_URL}/posts/{alice_post_id}", headers={
            "Authorization": f"Bearer {bob_token}"
        }, timeout=10)
        
        if resp.status_code != 403:
            return log_test("Delete: Forbidden (wrong user)", False, f"Expected 403, got {resp.status_code}")
        
        return log_test("Delete: Forbidden (wrong user)", True, "Correctly rejected")
    except Exception as e:
        return log_test("Delete: Forbidden (wrong user)", False, f"Exception: {str(e)}")

def test_delete_own_post():
    """Test DELETE /posts/:id with correct user"""
    global alice_post_id_2
    try:
        # First create a new post to delete
        resp = requests.post(f"{BASE_URL}/posts", json={
            "title": "Post to delete",
            "content": "This will be deleted",
            "community": "campus"
        }, headers={
            "Authorization": f"Bearer {alice_token}"
        }, timeout=10)
        
        if resp.status_code != 200:
            return log_test("Delete: Own post", False, f"Failed to create post: {resp.status_code}")
        
        alice_post_id_2 = resp.json()["post"]["id"]
        
        # Now delete it
        resp = requests.delete(f"{BASE_URL}/posts/{alice_post_id_2}", headers={
            "Authorization": f"Bearer {alice_token}"
        }, timeout=10)
        
        if resp.status_code != 200:
            return log_test("Delete: Own post", False, f"Expected 200, got {resp.status_code}: {resp.text}")
        
        return log_test("Delete: Own post", True, "Post deleted successfully")
    except Exception as e:
        return log_test("Delete: Own post", False, f"Exception: {str(e)}")

def test_admin_create_user():
    """Create admin@harvard.edu user"""
    global admin_token, admin_user
    try:
        resp = requests.post(f"{BASE_URL}/auth/signup", json={
            "email": "admin@harvard.edu",
            "password": "adminpass123"
        }, timeout=10)
        
        if resp.status_code != 200:
            return log_test("Admin: Create admin user", False, f"Expected 200, got {resp.status_code}: {resp.text}")
        
        data = resp.json()
        admin_token = data["token"]
        admin_user = data["user"]
        
        return log_test("Admin: Create admin user", True, f"Admin user created: {admin_user.get('anonName')}")
    except Exception as e:
        return log_test("Admin: Create admin user", False, f"Exception: {str(e)}")

def test_admin_promote_correct_secret():
    """Test POST /auth/promote with correct secret"""
    try:
        resp = requests.post(f"{BASE_URL}/auth/promote", json={
            "email": "admin@harvard.edu",
            "secret": ADMIN_SECRET
        }, timeout=10)
        
        if resp.status_code != 200:
            return log_test("Admin: Promote with correct secret", False, f"Expected 200, got {resp.status_code}: {resp.text}")
        
        return log_test("Admin: Promote with correct secret", True, "User promoted to admin")
    except Exception as e:
        return log_test("Admin: Promote with correct secret", False, f"Exception: {str(e)}")

def test_admin_promote_wrong_secret():
    """Test POST /auth/promote with wrong secret"""
    try:
        resp = requests.post(f"{BASE_URL}/auth/promote", json={
            "email": "admin@harvard.edu",
            "secret": "wrong_secret"
        }, timeout=10)
        
        if resp.status_code != 403:
            return log_test("Admin: Promote with wrong secret", False, f"Expected 403, got {resp.status_code}")
        
        return log_test("Admin: Promote with wrong secret", True, "Correctly rejected wrong secret")
    except Exception as e:
        return log_test("Admin: Promote with wrong secret", False, f"Exception: {str(e)}")

def test_admin_login_verify_role():
    """Login as admin and verify role"""
    global admin_token
    try:
        # Login again to get fresh token with admin role
        resp = requests.post(f"{BASE_URL}/auth/login", json={
            "email": "admin@harvard.edu",
            "password": "adminpass123"
        }, timeout=10)
        
        if resp.status_code != 200:
            return log_test("Admin: Login and verify role", False, f"Expected 200, got {resp.status_code}")
        
        admin_token = resp.json()["token"]
        
        # Check /auth/me
        resp = requests.get(f"{BASE_URL}/auth/me", headers={
            "Authorization": f"Bearer {admin_token}"
        }, timeout=10)
        
        if resp.status_code != 200:
            return log_test("Admin: Login and verify role", False, f"Expected 200, got {resp.status_code}")
        
        data = resp.json()
        if data.get("user", {}).get("role") != "admin":
            return log_test("Admin: Login and verify role", False, f"Expected role=admin, got {data.get('user', {}).get('role')}")
        
        return log_test("Admin: Login and verify role", True, "Admin role verified")
    except Exception as e:
        return log_test("Admin: Login and verify role", False, f"Exception: {str(e)}")

def test_admin_get_posts():
    """Test GET /admin/posts"""
    try:
        resp = requests.get(f"{BASE_URL}/admin/posts", headers={
            "Authorization": f"Bearer {admin_token}"
        }, timeout=10)
        
        if resp.status_code != 200:
            return log_test("Admin: GET /admin/posts", False, f"Expected 200, got {resp.status_code}: {resp.text}")
        
        data = resp.json()
        if "posts" not in data:
            return log_test("Admin: GET /admin/posts", False, f"Missing posts in response: {data}")
        
        # Check if posts include authorEmail
        if data["posts"] and "authorEmail" not in data["posts"][0]:
            return log_test("Admin: GET /admin/posts", False, f"Missing authorEmail in posts")
        
        return log_test("Admin: GET /admin/posts", True, f"{len(data['posts'])} posts with authorEmail")
    except Exception as e:
        return log_test("Admin: GET /admin/posts", False, f"Exception: {str(e)}")

def test_admin_get_users():
    """Test GET /admin/users"""
    try:
        resp = requests.get(f"{BASE_URL}/admin/users", headers={
            "Authorization": f"Bearer {admin_token}"
        }, timeout=10)
        
        if resp.status_code != 200:
            return log_test("Admin: GET /admin/users", False, f"Expected 200, got {resp.status_code}")
        
        data = resp.json()
        if "users" not in data:
            return log_test("Admin: GET /admin/users", False, f"Missing users in response: {data}")
        
        return log_test("Admin: GET /admin/users", True, f"{len(data['users'])} users returned")
    except Exception as e:
        return log_test("Admin: GET /admin/users", False, f"Exception: {str(e)}")

def test_admin_get_reports():
    """Test GET /admin/reports"""
    try:
        resp = requests.get(f"{BASE_URL}/admin/reports", headers={
            "Authorization": f"Bearer {admin_token}"
        }, timeout=10)
        
        if resp.status_code != 200:
            return log_test("Admin: GET /admin/reports", False, f"Expected 200, got {resp.status_code}")
        
        data = resp.json()
        if "reports" not in data:
            return log_test("Admin: GET /admin/reports", False, f"Missing reports in response: {data}")
        
        return log_test("Admin: GET /admin/reports", True, f"{len(data['reports'])} reports returned")
    except Exception as e:
        return log_test("Admin: GET /admin/reports", False, f"Exception: {str(e)}")

def test_admin_delete_post():
    """Test DELETE /admin/posts/:id"""
    try:
        # Create a post as alice
        resp = requests.post(f"{BASE_URL}/posts", json={
            "title": "Post to be removed by admin",
            "content": "Admin will remove this",
            "community": "campus"
        }, headers={
            "Authorization": f"Bearer {alice_token}"
        }, timeout=10)
        
        if resp.status_code != 200:
            return log_test("Admin: Delete post", False, f"Failed to create post: {resp.status_code}")
        
        post_id = resp.json()["post"]["id"]
        
        # Delete as admin
        resp = requests.delete(f"{BASE_URL}/admin/posts/{post_id}", headers={
            "Authorization": f"Bearer {admin_token}"
        }, timeout=10)
        
        if resp.status_code != 200:
            return log_test("Admin: Delete post", False, f"Expected 200, got {resp.status_code}: {resp.text}")
        
        # Verify post is not in public listing (removed=true filtered out)
        resp = requests.get(f"{BASE_URL}/posts", timeout=10)
        data = resp.json()
        found = any(p.get("id") == post_id for p in data["posts"])
        
        if found:
            return log_test("Admin: Delete post", False, f"Removed post still appears in listing")
        
        return log_test("Admin: Delete post", True, "Post removed and filtered from listing")
    except Exception as e:
        return log_test("Admin: Delete post", False, f"Exception: {str(e)}")

def test_admin_suspend_user():
    """Test POST /admin/users/:id/suspend"""
    try:
        # Suspend bob
        resp = requests.post(f"{BASE_URL}/admin/users/{bob_user['id']}/suspend", json={
            "suspended": True
        }, headers={
            "Authorization": f"Bearer {admin_token}"
        }, timeout=10)
        
        if resp.status_code != 200:
            return log_test("Admin: Suspend user", False, f"Expected 200, got {resp.status_code}: {resp.text}")
        
        # Try to login as bob
        resp = requests.post(f"{BASE_URL}/auth/login", json={
            "email": "bob@stanford.edu",
            "password": "bobpass123"
        }, timeout=10)
        
        if resp.status_code != 403:
            return log_test("Admin: Suspend user", False, f"Expected 403 for suspended user login, got {resp.status_code}")
        
        data = resp.json()
        if "suspended" not in data.get("error", "").lower():
            return log_test("Admin: Suspend user", False, f"Expected 'suspended' error, got: {data}")
        
        return log_test("Admin: Suspend user", True, "User suspended, login blocked")
    except Exception as e:
        return log_test("Admin: Suspend user", False, f"Exception: {str(e)}")

def test_admin_reinstate_user():
    """Test POST /admin/users/:id/suspend with suspended=false"""
    global bob_token
    try:
        # Reinstate bob
        resp = requests.post(f"{BASE_URL}/admin/users/{bob_user['id']}/suspend", json={
            "suspended": False
        }, headers={
            "Authorization": f"Bearer {admin_token}"
        }, timeout=10)
        
        if resp.status_code != 200:
            return log_test("Admin: Reinstate user", False, f"Expected 200, got {resp.status_code}: {resp.text}")
        
        # Try to login as bob
        resp = requests.post(f"{BASE_URL}/auth/login", json={
            "email": "bob@stanford.edu",
            "password": "bobpass123"
        }, timeout=10)
        
        if resp.status_code != 200:
            return log_test("Admin: Reinstate user", False, f"Expected 200 for reinstated user login, got {resp.status_code}")
        
        bob_token = resp.json()["token"]
        return log_test("Admin: Reinstate user", True, "User reinstated, login successful")
    except Exception as e:
        return log_test("Admin: Reinstate user", False, f"Exception: {str(e)}")

def test_admin_endpoint_non_admin():
    """Test admin endpoint with non-admin user"""
    try:
        resp = requests.get(f"{BASE_URL}/admin/posts", headers={
            "Authorization": f"Bearer {alice_token}"
        }, timeout=10)
        
        if resp.status_code != 403:
            return log_test("Admin: Non-admin access", False, f"Expected 403, got {resp.status_code}")
        
        return log_test("Admin: Non-admin access", True, "Correctly rejected non-admin")
    except Exception as e:
        return log_test("Admin: Non-admin access", False, f"Exception: {str(e)}")

def main():
    """Run all tests"""
    print("=" * 80)
    print("SOCRATIC BACKEND API TEST SUITE")
    print("=" * 80)
    print(f"Base URL: {BASE_URL}")
    print("=" * 80)
    print()
    
    tests = [
        # AUTH
        ("AUTH", [
            test_auth_signup_valid,
            test_auth_signup_duplicate,
            test_auth_signup_non_edu,
            test_auth_signup_ac_in,
            test_auth_signup_short_password,
            test_auth_login_correct,
            test_auth_login_wrong_password,
            test_auth_me,
        ]),
        # COMMUNITIES
        ("COMMUNITIES", [
            test_communities,
        ]),
        # POSTS
        ("POSTS", [
            test_posts_create_with_auth,
            test_posts_create_without_auth,
            test_posts_create_empty_title,
            test_posts_get,
            test_posts_filter_community,
            test_posts_search,
            test_posts_sort,
        ]),
        # VOTING
        ("VOTING", [
            test_create_bob_user,
            test_vote_upvote,
            test_vote_downvote,
            test_vote_clear,
        ]),
        # COMMENTS
        ("COMMENTS", [
            test_comments_create,
            test_comments_create_nested,
            test_comments_get,
            test_comments_count_in_posts,
        ]),
        # DELETE
        ("DELETE", [
            test_delete_forbidden,
            test_delete_own_post,
        ]),
        # ADMIN
        ("ADMIN", [
            test_admin_create_user,
            test_admin_promote_correct_secret,
            test_admin_promote_wrong_secret,
            test_admin_login_verify_role,
            test_admin_get_posts,
            test_admin_get_users,
            test_admin_get_reports,
            test_admin_delete_post,
            test_admin_suspend_user,
            test_admin_reinstate_user,
            test_admin_endpoint_non_admin,
        ]),
    ]
    
    total_passed = 0
    total_failed = 0
    
    for section, section_tests in tests:
        print(f"\n{'=' * 80}")
        print(f"SECTION: {section}")
        print(f"{'=' * 80}\n")
        
        for test_func in section_tests:
            result = test_func()
            if result:
                total_passed += 1
            else:
                total_failed += 1
        
        print()
    
    print("=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    print(f"Total Passed: {total_passed}")
    print(f"Total Failed: {total_failed}")
    print(f"Success Rate: {total_passed / (total_passed + total_failed) * 100:.1f}%")
    print("=" * 80)
    
    return 0 if total_failed == 0 else 1

if __name__ == "__main__":
    sys.exit(main())
