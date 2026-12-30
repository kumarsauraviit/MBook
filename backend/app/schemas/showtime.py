from pydantic import BaseModel,ConfigDict,Field,model_validator
from datetime import datetime
class ShowtimeCreate(BaseModel):
    movie_id: int
    screen_id: int
    start_time: datetime
    end_time: datetime
    @model_validator(mode="after")
    def validate_timing(self):
        if self.end_time <= self.start_time:
            raise ValueError("End time must be after start time")

        if self.start_time.tzinfo is None or self.end_time.tzinfo is None:
            raise ValueError("Start and end time must include timezone information")

        return self
    
class ShowtimeUpdate(BaseModel):
    movie_id: int | None = None
    screen_id: int | None = None
    start_time: datetime | None = None
    end_time: datetime | None = None


class ShowtimeResponse(BaseModel):
    id: int
    movie_id: int
    screen_id: int
    start_time: datetime
    end_time: datetime

    model_config = ConfigDict(from_attributes=True)