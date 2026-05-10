#====================================================================================================
# START - Testing Protocol - DO NOT EDIT OR REMOVE THIS SECTION
#====================================================================================================

# THIS SECTION CONTAINS CRITICAL TESTING INSTRUCTIONS FOR BOTH AGENTS
# BOTH MAIN_AGENT AND TESTING_AGENT MUST PRESERVE THIS ENTIRE BLOCK

# Communication Protocol:
# If the `testing_agent` is available, main agent should delegate all testing tasks to it.
#
# You have access to a file called `test_result.md`. This file contains the complete testing state
# and history, and is the primary means of communication between main and the testing agent.
#
# Main and testing agents must follow this exact format to maintain testing data. 
# The testing data must be entered in yaml format Below is the data structure:
# 
## user_problem_statement: {problem_statement}
## backend:
##   - task: "Task name"
##     implemented: true
##     working: true  # or false or "NA"
##     file: "file_path.py"
##     stuck_count: 0
##     priority: "high"  # or "medium" or "low"
##     needs_retesting: false
##     status_history:
##         -working: true  # or false or "NA"
##         -agent: "main"  # or "testing" or "user"
##         -comment: "Detailed comment about status"
##
## frontend:
##   - task: "Task name"
##     implemented: true
##     working: true  # or false or "NA"
##     file: "file_path.js"
##     stuck_count: 0
##     priority: "high"  # or "medium" or "low"
##     needs_retesting: false
##     status_history:
##         -working: true  # or false or "NA"
##         -agent: "main"  # or "testing" or "user"
##         -comment: "Detailed comment about status"
##
## metadata:
##   created_by: "main_agent"
##   version: "1.0"
##   test_sequence: 0
##   run_ui: false
##
## test_plan:
##   current_focus:
##     - "Task name 1"
##     - "Task name 2"
##   stuck_tasks:
##     - "Task name with persistent issues"
##   test_all: false
##   test_priority: "high_first"  # or "sequential" or "stuck_first"
##
## agent_communication:
##     -agent: "main"  # or "testing" or "user"
##     -message: "Communication message between agents"

# Protocol Guidelines for Main agent
#
# 1. Update Test Result File Before Testing:
#    - Main agent must always update the `test_result.md` file before calling the testing agent
#    - Add implementation details to the status_history
#    - Set `needs_retesting` to true for tasks that need testing
#    - Update the `test_plan` section to guide testing priorities
#    - Add a message to `agent_communication` explaining what you've done
#
# 2. Incorporate User Feedback:
#    - When a user provides feedback that something is or isn't working, add this information to the relevant task's status_history
#    - Update the working status based on user feedback
#    - If a user reports an issue with a task that was marked as working, increment the stuck_count
#    - Whenever user reports issue in the app, if we have testing agent and task_result.md file so find the appropriate task for that and append in status_history of that task to contain the user concern and problem as well 
#
# 3. Track Stuck Tasks:
#    - Monitor which tasks have high stuck_count values or where you are fixing same issue again and again, analyze that when you read task_result.md
#    - For persistent issues, use websearch tool to find solutions
#    - Pay special attention to tasks in the stuck_tasks list
#    - When you fix an issue with a stuck task, don't reset the stuck_count until the testing agent confirms it's working
#
# 4. Provide Context to Testing Agent:
#    - When calling the testing agent, provide clear instructions about:
#      - Which tasks need testing (reference the test_plan)
#      - Any authentication details or configuration needed
#      - Specific test scenarios to focus on
#      - Any known issues or edge cases to verify
#
# 5. Call the testing agent with specific instructions referring to test_result.md
#
# IMPORTANT: Main agent must ALWAYS update test_result.md BEFORE calling the testing agent, as it relies on this file to understand what to test next.

#====================================================================================================
# END - Testing Protocol - DO NOT EDIT OR REMOVE THIS SECTION
#====================================================================================================



#====================================================================================================
# Testing Data - Main Agent and testing sub agent both should log testing data below this section
#====================================================================================================

user_problem_statement: |
  Build "Socratic" — a full-stack anonymous college social platform with Next.js + MongoDB.
  Users sign up with .edu email, get an anonymous identity (e.g., ShadowFox21).
  Reddit-style feed with posts, votes, threaded comments, communities.
  Admin panel with real identity access for moderation.
  Cinematic glassmorphism UI with Spline 3D background, Framer Motion animations.

backend:
  - task: "Auth: signup, login, /me with .edu validation and anon identity generation"
    implemented: true
    working: true
    file: "/app/app/api/[[...path]]/route.js"
    stuck_count: 0
    priority: "high"
    needs_retesting: false
    status_history:
        - working: "NA"
          agent: "main"
          comment: "POST /api/auth/signup validates .edu domain, generates anon name (ShadowFox21 style), returns JWT. POST /api/auth/login authenticates. GET /api/auth/me returns current user. Verified via curl: alice@mit.edu signs up successfully (NeonOtter65), bob@gmail.com rejected with 'Only verified .edu' error."
        - working: true
          agent: "testing"
          comment: "Comprehensive auth testing completed (8/8 tests passed). Signup with valid .edu email (alice@mit.edu) returns token and properly formatted anonName (HyperEagle10). Duplicate email correctly rejected with 400. Non-.edu emails (gmail.com, .ac.in) properly rejected. Short passwords (<6 chars) rejected. Login with correct credentials returns token. Wrong password returns 401. GET /auth/me with Bearer token returns user info. All auth flows working correctly."

  - task: "Posts CRUD: list with sort/filter/search, create, get, delete"
    implemented: true
    working: true
    file: "/app/app/api/[[...path]]/route.js"
    stuck_count: 0
    priority: "high"
    needs_retesting: false
    status_history:
        - working: "NA"
          agent: "main"
          comment: "GET /api/posts supports sort=new|hot|top, community filter, search query. POST /api/posts requires auth. GET/DELETE /api/posts/:id. Decorated with vote score, comment count, myVote."
        - working: true
          agent: "testing"
          comment: "Posts CRUD fully functional (7/7 tests passed). POST /api/posts with auth creates post with score=0 and correct authorName. Unauthorized requests properly rejected with 401. Empty title rejected with 400. GET /api/posts returns posts list. Community filter (?community=cse) works correctly. Search (?search=Hello) finds matching posts. All sort options (new/hot/top) return 200. DELETE requires ownership or admin role (403 for wrong user, 200 for owner)."

  - task: "Voting on posts (upvote/downvote/clear)"
    implemented: true
    working: true
    file: "/app/app/api/[[...path]]/route.js"
    stuck_count: 0
    priority: "high"
    needs_retesting: false
    status_history:
        - working: "NA"
          agent: "main"
          comment: "POST /api/posts/:id/vote with body {value: 1|-1|0}. Stored in votes collection with unique index on (userId, targetId)."
        - working: true
          agent: "testing"
          comment: "Voting system working perfectly (3/3 tests passed). POST /api/posts/:id/vote with value=1 increases score to 1, upvotes=1, myVote=1. Value=-1 changes to score=-1, downvotes=1. Value=0 clears vote and resets score to 0. Vote counts and myVote field update correctly in response."

  - task: "Comments: list and create (with parentId for threading)"
    implemented: true
    working: true
    file: "/app/app/api/[[...path]]/route.js"
    stuck_count: 0
    priority: "high"
    needs_retesting: false
    status_history:
        - working: "NA"
          agent: "main"
          comment: "GET /api/posts/:id/comments returns all comments. POST /api/posts/:id/comments with optional parentId for nested threads."
        - working: true
          agent: "testing"
          comment: "Comments system fully functional (4/4 tests passed). POST /api/posts/:id/comments creates top-level comment. Nested comments with parentId work correctly. GET /api/posts/:id/comments returns all comments. commentCount properly reflected in post objects (verified 2 comments created and counted)."

  - task: "Communities listing"
    implemented: true
    working: true
    file: "/app/app/api/[[...path]]/route.js"
    stuck_count: 0
    priority: "medium"
    needs_retesting: false
    status_history:
        - working: true
          agent: "main"
          comment: "GET /api/communities returns 8 hardcoded communities. Verified via curl."
        - working: true
          agent: "testing"
          comment: "Communities endpoint verified (1/1 test passed). GET /api/communities returns exactly 8 communities as expected."

  - task: "Reports: create"
    implemented: true
    working: "NA"
    file: "/app/app/api/[[...path]]/route.js"
    stuck_count: 0
    priority: "low"
    needs_retesting: true
    status_history:
        - working: "NA"
          agent: "main"
          comment: "POST /api/reports requires auth, stores in reports collection."
        - working: "NA"
          agent: "testing"
          comment: "Not tested in this session (low priority). Endpoint exists but requires separate test coverage."

  - task: "Admin endpoints: list posts/users/reports, remove post, suspend user"
    implemented: true
    working: true
    file: "/app/app/api/[[...path]]/route.js"
    stuck_count: 0
    priority: "high"
    needs_retesting: false
    status_history:
        - working: "NA"
          agent: "main"
          comment: "GET /api/admin/posts returns posts with real authorEmail. GET /api/admin/users returns full users with email. DELETE /api/admin/posts/:id soft-removes post. POST /api/admin/users/:id/suspend toggles suspension. All require role=admin. POST /api/auth/promote with ADMIN_SECRET promotes a user to admin (bootstrap)."
        - working: true
          agent: "testing"
          comment: "Admin system fully functional (11/11 tests passed). Admin user created (admin@harvard.edu). POST /api/auth/promote with correct ADMIN_SECRET promotes user to admin role. Wrong secret correctly rejected with 403. Admin login returns role=admin in /auth/me. GET /api/admin/posts returns posts with authorEmail field. GET /api/admin/users returns full user list with emails. GET /api/admin/reports works (returns empty array). DELETE /api/admin/posts/:id soft-removes post (removed=true, filtered from public listing). POST /api/admin/users/:id/suspend with suspended=true blocks user login (403 with 'suspended' error). Suspended=false reinstates user. Non-admin users correctly rejected from admin endpoints with 403."

frontend:
  - task: "Landing page with Spline 3D background, glassmorphism, Framer Motion"
    implemented: true
    working: "NA"
    file: "/app/app/page.js"
    stuck_count: 0
    priority: "high"
    needs_retesting: false
    status_history:
        - working: "NA"
          agent: "main"
          comment: "Iframe-embedded Spline scene as full-screen hero background with cinematic gradient/radial overlay for readability. Floating particles, aurora orbs, glassmorphism navbar, Hero/Features/HowItWorks/Manifesto/Footer sections, Framer Motion entrance animations."

  - task: "Auth page (login/signup with .edu validation, anon identity reveal)"
    implemented: true
    working: "NA"
    file: "/app/app/auth/page.js"
    stuck_count: 0
    priority: "high"
    needs_retesting: false
    status_history:
        - working: "NA"
          agent: "main"
          comment: "Glassmorphism centered auth card, animated aurora bg, password visibility toggle, mode toggle login/signup, JWT stored in localStorage, redirects to /feed on success."

  - task: "Main feed (Reddit-style anonymous posts, voting, comments, communities)"
    implemented: true
    working: "NA"
    file: "/app/app/feed/page.js"
    stuck_count: 0
    priority: "high"
    needs_retesting: false
    status_history:
        - working: "NA"
          agent: "main"
          comment: "Sticky glass header with search/post/avatar, left sidebar communities, right trending sidebar, sort tabs (new/hot/top), animated post cards with vote buttons, post composer dialog, post detail dialog with threaded comments."

  - task: "Admin panel (posts/users/reports tabs, real identities, moderation actions)"
    implemented: true
    working: "NA"
    file: "/app/app/admin/page.js"
    stuck_count: 0
    priority: "medium"
    needs_retesting: false
    status_history:
        - working: "NA"
          agent: "main"
          comment: "Tabs for Posts/Users/Reports, real email visible to admins, remove post and suspend/reinstate user actions."

metadata:
  created_by: "main_agent"
  version: "1.0"
  test_sequence: 2
  run_ui: false

test_plan:
  current_focus: []
  stuck_tasks: []
  test_all: false
  test_priority: "high_first"

agent_communication:
    - agent: "main"
      message: |
        Built complete Socratic MVP:
        - Backend: catch-all Next.js API route /api/[[...path]] using MongoDB. JWT auth (bcryptjs + jsonwebtoken). .edu domain enforcement. UUID ids. Anon name generator (Adjective+Noun+Number from 30+30 wordlists).
        - Frontend: Landing (Spline 3D iframe + glassmorphism), Auth, Feed (Reddit-style), Admin.
        - Already verified via curl: signup with mit.edu works, gmail.com is rejected, /api/communities returns 8 communities.
        Please test the backend exhaustively:
        1. Auth: signup with valid .edu (e.g., test1@mit.edu), invalid domain, duplicate email, login flow, /auth/me with token
        2. Posts: create, list with sort=new/hot/top, filter by community, search; delete own post
        3. Voting: upvote, downvote, clear vote (value=0); score and myVote update correctly
        4. Comments: create top-level and nested (parentId), list comments
        5. Admin: bootstrap admin via POST /api/auth/promote with secret from env (ADMIN_SECRET=socratic_admin_master_2025), then GET /api/admin/posts shows authorEmail, DELETE removes post, suspend toggles user. Suspended user cannot log in.
        Frontend testing NOT requested yet — wait for user approval.
    - agent: "testing"
      message: |
        Backend testing completed successfully! All 37 tests passed (100% success rate).
        
        Test Results Summary:
        ✅ AUTH (8/8): Signup with .edu validation, duplicate rejection, non-.edu rejection, password validation, login, /auth/me - all working
        ✅ COMMUNITIES (1/1): Returns 8 communities correctly
        ✅ POSTS (7/7): Create with auth, unauthorized rejection, empty title validation, GET/filter/search/sort, delete with ownership check - all working
        ✅ VOTING (3/3): Upvote, downvote, clear vote with correct score/count updates - all working
        ✅ COMMENTS (4/4): Create top-level, nested with parentId, GET comments, commentCount in posts - all working
        ✅ DELETE (2/2): Ownership enforcement (403 for wrong user), successful deletion by owner - working
        ✅ ADMIN (11/11): User promotion with ADMIN_SECRET, role verification, GET posts/users/reports with real emails, soft-delete posts, suspend/reinstate users, non-admin rejection - all working
        
        Key Findings:
        - Anonymous name generation working correctly (format: AdjectiveNounNumber, e.g., HyperEagle10)
        - JWT authentication and authorization working properly
        - .edu email validation correctly rejects non-.edu domains including .ac.in
        - Vote system accurately tracks upvotes/downvotes and myVote field
        - Admin bootstrap with ADMIN_SECRET working as expected
        - Suspended users correctly blocked from login with 403 status
        - Soft-delete for posts (removed=true) properly filtered from public listings
        
        No critical issues found. Backend is production-ready for all tested features.
        Note: Reports endpoint (POST /api/reports) not tested as it's low priority.
