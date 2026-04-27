import os
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import json

try:
    from google.auth.transport.requests import Request
    from google.oauth2.service_account import Credentials
    from google.auth.oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    GOOGLE_AVAILABLE = True
except ImportError:
    GOOGLE_AVAILABLE = False

class CalendarIntegration:
    """Interface with Google Calendar for schedule context"""
    
    def __init__(self, credentials_file: Optional[str] = None):
        self.service = None
        self.available = False
        
        if GOOGLE_AVAILABLE and credentials_file and os.path.exists(credentials_file):
            try:
                self.setup_google_calendar(credentials_file)
            except Exception as e:
                print(f"⚠️  Calendar setup failed: {e}")
        else:
            print("ℹ️  Google Calendar not configured (optional)")
    
    def setup_google_calendar(self, credentials_file: str):
        """Setup Google Calendar service"""
        try:
            creds = None
            SCOPES = ['https://www.googleapis.com/auth/calendar.readonly']
            
            if os.path.exists('token.json'):
                from google.auth.transport.requests import Request
                from google.oauth2.credentials import Credentials
                creds = Credentials.from_authorized_user_file('token.json', SCOPES)
            
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                else:
                    flow = InstalledAppFlow.from_client_secrets_file(
                        credentials_file, SCOPES)
                    creds = flow.run_local_server(port=0)
                
                with open('token.json', 'w') as token:
                    token.write(creds.to_json())
            
            self.service = build('calendar', 'v3', credentials=creds)
            self.available = True
            print("✅ Google Calendar connected")
        
        except Exception as e:
            print(f"❌ Calendar setup error: {e}")
            self.available = False
    
    def get_upcoming_events(self, days_ahead: int = 7) -> List[Dict]:
        """Get upcoming calendar events"""
        if not self.available or not self.service:
            return self._get_demo_events(days_ahead)
        
        try:
            now = datetime.utcnow().isoformat() + 'Z'
            end = (datetime.utcnow() + timedelta(days=days_ahead)).isoformat() + 'Z'
            
            events_result = self.service.events().list(
                calendarId='primary',
                timeMin=now,
                timeMax=end,
                maxResults=10,
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            events = events_result.get('items', [])
            return [self._format_event(e) for e in events]
        
        except Exception as e:
            print(f"❌ Error fetching events: {e}")
            return self._get_demo_events(days_ahead)
    
    def _format_event(self, event: Dict) -> Dict:
        """Format calendar event"""
        start = event['start'].get('dateTime', event['start'].get('date'))
        end = event['end'].get('dateTime', event['end'].get('date'))
        
        return {
            "title": event.get('summary', 'Untitled'),
            "start": start,
            "end": end,
            "description": event.get('description', ''),
            "location": event.get('location', '')
        }
    
    def _get_demo_events(self, days_ahead: int = 7) -> List[Dict]:
        """Return sample events for demo/testing"""
        now = datetime.now()
        demo_events = [
            {
                "title": "Study Session",
                "start": (now + timedelta(hours=2)).isoformat(),
                "end": (now + timedelta(hours=4)).isoformat(),
                "description": "Python assignment due"
            },
            {
                "title": "Lunch Break",
                "start": (now + timedelta(hours=5)).isoformat(),
                "end": (now + timedelta(hours=6)).isoformat(),
                "description": "Break time"
            },
            {
                "title": "Project Meeting",
                "start": (now + timedelta(days=1)).isoformat(),
                "end": (now + timedelta(days=1, hours=1)).isoformat(),
                "description": "Team discussion"
            }
        ]
        return demo_events
    
    def get_free_time(self, days_ahead: int = 7) -> Dict:
        """Analyze free time in schedule"""
        events = self.get_upcoming_events(days_ahead)
        
        if not events:
            return {"message": "No events scheduled - plenty of free time!"}
        
        total_hours = days_ahead * 24
        event_hours = len(events) * 2  # Estimate 2 hours per event
        free_hours = total_hours - event_hours
        
        return {
            "total_hours_in_period": total_hours,
            "estimated_event_hours": event_hours,
            "estimated_free_hours": free_hours,
            "upcoming_events": len(events),
            "suggestion": "Good time to schedule work or relaxation!" if free_hours > 20 else "You're busy! Remember to take breaks."
        }
    
    def is_busy_now(self) -> Dict:
        """Check if user is busy right now"""
        events = self.get_upcoming_events(days_ahead=1)
        now = datetime.now()
        
        for event in events:
            start = datetime.fromisoformat(event['start'].replace('Z', '+00:00'))
            end = datetime.fromisoformat(event['end'].replace('Z', '+00:00'))
            
            if start <= now <= end:
                return {
                    "busy": True,
                    "current_event": event['title'],
                    "ends_at": event['end']
                }
        
        return {"busy": False, "message": "You're free right now!"}
    
    def get_context_for_ai(self, days_ahead: int = 3) -> str:
        """Generate context string for AI about user's schedule"""
        events = self.get_upcoming_events(days_ahead)
        
        if not events:
            return "User has no scheduled events in the next {days_ahead} days."
        
        event_list = "\n".join([
            f"- {e['title']} ({e['start']})"
            for e in events[:5]
        ])
        
        return f"""
User's upcoming schedule (next {days_ahead} days):
{event_list}

Consider their schedule when suggesting tasks or breaks."""
