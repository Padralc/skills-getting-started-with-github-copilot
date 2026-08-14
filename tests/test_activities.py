"""
Unit tests for activity management API endpoints using AAA (Arrange-Act-Assert) pattern.
"""

import pytest


class TestGetActivities:
    """Tests for GET /activities endpoint"""
    
    def test_get_activities_returns_all_activities(self, client):
        """Test that GET /activities returns all activities with correct structure"""
        # Arrange
        # (client and activities already initialized by fixtures)
        
        # Act
        response = client.get("/activities")
        
        # Assert
        assert response.status_code == 200
        activities_data = response.json()
        assert isinstance(activities_data, dict)
        assert len(activities_data) == 9
        assert "Chess Club" in activities_data
        assert "Programming Class" in activities_data
        assert "Gym Class" in activities_data
    
    def test_get_activities_response_structure(self, client):
        """Test that each activity has required fields"""
        # Arrange
        # (client and activities already initialized by fixtures)
        
        # Act
        response = client.get("/activities")
        activities_data = response.json()
        
        # Assert
        chess_club = activities_data["Chess Club"]
        assert "description" in chess_club
        assert "schedule" in chess_club
        assert "max_participants" in chess_club
        assert "participants" in chess_club
        assert isinstance(chess_club["participants"], list)


class TestSignupForActivity:
    """Tests for POST /activities/{activity_name}/signup endpoint"""
    
    def test_signup_success(self, client):
        """Test successful signup to an activity"""
        # Arrange
        email = "newstudent@mergington.edu"
        activity = "Chess Club"
        
        # Act
        response = client.post(
            f"/activities/{activity}/signup",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 200
        assert response.json()["message"] == f"Signed up {email} for {activity}"
        # Verify participant was added
        activities_response = client.get("/activities")
        updated_activities = activities_response.json()
        assert email in updated_activities[activity]["participants"]
    
    def test_signup_duplicate_rejection(self, client):
        """Test that signup rejects duplicate registrations"""
        # Arrange
        email = "michael@mergington.edu"  # Already in Chess Club
        activity = "Chess Club"
        
        # Act
        response = client.post(
            f"/activities/{activity}/signup",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 400
        assert "already signed up" in response.json()["detail"]
    
    def test_signup_activity_not_found(self, client):
        """Test signup fails when activity does not exist"""
        # Arrange
        email = "newstudent@mergington.edu"
        activity = "Nonexistent Activity"
        
        # Act
        response = client.post(
            f"/activities/{activity}/signup",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 404
        assert "Activity not found" in response.json()["detail"]
    
    def test_signup_multiple_activities(self, client):
        """Test that a student can signup for multiple activities"""
        # Arrange
        email = "versatile@student.edu"
        
        # Act - signup for first activity
        response1 = client.post(
            "/activities/Chess Club/signup",
            params={"email": email}
        )
        
        # Act - signup for second activity
        response2 = client.post(
            "/activities/Programming Class/signup",
            params={"email": email}
        )
        
        # Assert
        assert response1.status_code == 200
        assert response2.status_code == 200
        activities_response = client.get("/activities")
        activities_data = activities_response.json()
        assert email in activities_data["Chess Club"]["participants"]
        assert email in activities_data["Programming Class"]["participants"]


class TestUnregisterFromActivity:
    """Tests for DELETE /activities/{activity_name}/unregister endpoint"""
    
    def test_unregister_success(self, client):
        """Test successful unregistration from an activity"""
        # Arrange
        email = "michael@mergington.edu"  # Already in Chess Club
        activity = "Chess Club"
        
        # Act
        response = client.delete(
            f"/activities/{activity}/unregister",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 200
        assert response.json()["message"] == f"Unregistered {email} from {activity}"
        # Verify participant was removed
        activities_response = client.get("/activities")
        updated_activities = activities_response.json()
        assert email not in updated_activities[activity]["participants"]
    
    def test_unregister_not_registered(self, client):
        """Test unregister fails when student is not registered"""
        # Arrange
        email = "notregistered@mergington.edu"
        activity = "Chess Club"
        
        # Act
        response = client.delete(
            f"/activities/{activity}/unregister",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 400
        assert "not registered" in response.json()["detail"]
    
    def test_unregister_activity_not_found(self, client):
        """Test unregister fails when activity does not exist"""
        # Arrange
        email = "anyemail@mergington.edu"
        activity = "Nonexistent Activity"
        
        # Act
        response = client.delete(
            f"/activities/{activity}/unregister",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 404
        assert "Activity not found" in response.json()["detail"]
    
    def test_unregister_then_signup_again(self, client):
        """Test that a student can unregister and signup again"""
        # Arrange
        email = "michael@mergington.edu"  # Already in Chess Club
        activity = "Chess Club"
        
        # Act - unregister
        response1 = client.delete(
            f"/activities/{activity}/unregister",
            params={"email": email}
        )
        
        # Act - signup again
        response2 = client.post(
            f"/activities/{activity}/signup",
            params={"email": email}
        )
        
        # Assert
        assert response1.status_code == 200
        assert response2.status_code == 200
        activities_response = client.get("/activities")
        activities_data = activities_response.json()
        assert email in activities_data[activity]["participants"]


class TestActivityIsolation:
    """Tests to verify test isolation and state management"""
    
    def test_test_isolation_signup(self, client):
        """Test that signup in one test doesn't affect another"""
        # Arrange
        email = "isolated@test.edu"
        
        # Act
        response = client.post(
            "/activities/Chess Club/signup",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 200
        # This test added a participant; next test should have fresh state
    
    def test_fresh_state_after_previous_test(self, client):
        """Test that activities are reset to initial state"""
        # Arrange - get current Chess Club participants
        
        # Act
        activities_response = client.get("/activities")
        activities_data = activities_response.json()
        chess_club_participants = activities_data["Chess Club"]["participants"]
        
        # Assert - should only have original 2 participants, not the one added in previous test
        assert len(chess_club_participants) == 2
        assert "michael@mergington.edu" in chess_club_participants
        assert "daniel@mergington.edu" in chess_club_participants
        assert "isolated@test.edu" not in chess_club_participants
