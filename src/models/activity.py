"""
Database models for Strava activities.
"""
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

Base = declarative_base()


class Activity(Base):
    """Model for storing Strava activity data."""

    __tablename__ = 'activities'

    # Primary key
    id = Column(Integer, primary_key=True)  # Strava activity ID

    # Basic info
    name = Column(String)
    type = Column(String)
    sport_type = Column(String)

    # Timing
    start_date = Column(DateTime)
    start_date_local = Column(DateTime)
    timezone = Column(String)

    # Distance and duration
    distance = Column(Float)  # meters
    moving_time = Column(Integer)  # seconds
    elapsed_time = Column(Integer)  # seconds

    # Speed and pace
    average_speed = Column(Float)  # m/s
    max_speed = Column(Float)  # m/s

    # Elevation
    total_elevation_gain = Column(Float)  # meters
    elev_high = Column(Float)
    elev_low = Column(Float)

    # Performance metrics
    average_heartrate = Column(Float)
    max_heartrate = Column(Float)
    average_watts = Column(Float)
    max_watts = Column(Float)
    average_cadence = Column(Float)
    kilojoules = Column(Float)

    # Other
    calories = Column(Float)
    achievement_count = Column(Integer)
    kudos_count = Column(Integer)
    comment_count = Column(Integer)

    # Location
    start_latlng = Column(String)
    end_latlng = Column(String)

    # Raw data (store complete JSON for future use)
    raw_data = Column(JSON)

    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<Activity(id={self.id}, name='{self.name}', type='{self.type}')>"

    def to_dict(self):
        """Convert activity to dictionary format (Strava API format)."""
        # Format dates with timezone info (append 'Z' for UTC if no timezone)
        start_date_str = None
        if self.start_date:
            if self.start_date.tzinfo is None:
                start_date_str = self.start_date.isoformat() + 'Z'
            else:
                start_date_str = self.start_date.isoformat()

        start_date_local_str = None
        if self.start_date_local:
            if self.start_date_local.tzinfo is None:
                start_date_local_str = self.start_date_local.isoformat() + 'Z'
            else:
                start_date_local_str = self.start_date_local.isoformat()

        return {
            'id': self.id,
            'name': self.name,
            'type': self.type,
            'sport_type': self.sport_type,
            'start_date': start_date_str,
            'start_date_local': start_date_local_str,
            'timezone': self.timezone,
            'distance': self.distance,
            'moving_time': self.moving_time,
            'elapsed_time': self.elapsed_time,
            'average_speed': self.average_speed,
            'max_speed': self.max_speed,
            'total_elevation_gain': self.total_elevation_gain,
            'elev_high': self.elev_high,
            'elev_low': self.elev_low,
            'average_heartrate': self.average_heartrate,
            'max_heartrate': self.max_heartrate,
            'average_watts': self.average_watts,
            'max_watts': self.max_watts,
            'average_cadence': self.average_cadence,
            'kilojoules': self.kilojoules,
            'calories': self.calories,
            'achievement_count': self.achievement_count,
            'kudos_count': self.kudos_count,
            'comment_count': self.comment_count,
            'start_latlng': self.start_latlng,
            'end_latlng': self.end_latlng,
        }

    @classmethod
    def from_strava_dict(cls, data: dict):
        """Create Activity from Strava API response dictionary."""
        # Parse dates
        start_date = None
        if data.get('start_date'):
            start_date = datetime.fromisoformat(data['start_date'].replace('Z', '+00:00'))

        start_date_local = None
        if data.get('start_date_local'):
            start_date_local = datetime.fromisoformat(data['start_date_local'].replace('Z', '+00:00'))

        # Convert latlng lists to strings
        start_latlng = None
        if data.get('start_latlng'):
            start_latlng = ','.join(map(str, data['start_latlng']))

        end_latlng = None
        if data.get('end_latlng'):
            end_latlng = ','.join(map(str, data['end_latlng']))

        return cls(
            id=data['id'],
            name=data.get('name'),
            type=data.get('type'),
            sport_type=data.get('sport_type'),
            start_date=start_date,
            start_date_local=start_date_local,
            timezone=data.get('timezone'),
            distance=data.get('distance'),
            moving_time=data.get('moving_time'),
            elapsed_time=data.get('elapsed_time'),
            average_speed=data.get('average_speed'),
            max_speed=data.get('max_speed'),
            total_elevation_gain=data.get('total_elevation_gain'),
            elev_high=data.get('elev_high'),
            elev_low=data.get('elev_low'),
            average_heartrate=data.get('average_heartrate'),
            max_heartrate=data.get('max_heartrate'),
            average_watts=data.get('average_watts'),
            max_watts=data.get('max_watts'),
            average_cadence=data.get('average_cadence'),
            kilojoules=data.get('kilojoules'),
            calories=data.get('calories'),
            achievement_count=data.get('achievement_count'),
            kudos_count=data.get('kudos_count'),
            comment_count=data.get('comment_count'),
            start_latlng=start_latlng,
            end_latlng=end_latlng,
            raw_data=data,
        )


def create_database(db_path: str):
    """
    Create the database and tables.

    Args:
        db_path: Path to SQLite database file
    """
    engine = create_engine(f'sqlite:///{db_path}')
    Base.metadata.create_all(engine)
    return engine


def get_session(db_path: str):
    """
    Get a database session.

    Args:
        db_path: Path to SQLite database file

    Returns:
        SQLAlchemy session
    """
    engine = create_engine(f'sqlite:///{db_path}')
    Base.metadata.create_all(engine)  # Create tables if they don't exist
    Session = sessionmaker(bind=engine)
    return Session()
