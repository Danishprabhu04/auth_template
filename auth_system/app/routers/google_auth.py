from fastapi import APIRouter, Request, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.config.database import AsyncSessionLocal
from app.models.user import User
from app.schemas.token import Token
from app.utils.security import create_access_token
from app.utils.google_oauth import get_google_user_info
from sqlalchemy.future import select
import requests

router = APIRouter(prefix="/google", tags=["Google OAuth"])

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session

@router.get("/login")
async def google_login():
    from app.config.database import settings
    google_auth_url = (
        f"https://accounts.google.com/o/oauth2/auth?"
        f"client_id={settings.GOOGLE_CLIENT_ID}&"
        f"redirect_uri={settings.FRONTEND_URL}/auth/google/callback&"
        f"response_type=code&"
        f"scope=openid email profile"
    )
    return {"auth_url": google_auth_url}

@router.get("/callback")
async def google_callback(code: str, db: AsyncSession = Depends(get_db)):
    from app.config.database import settings
    
    # Exchange code for access token
    token_url = "https://oauth2.googleapis.com/token"
    token_data = {
        "client_id": settings.GOOGLE_CLIENT_ID,
        "client_secret": settings.GOOGLE_CLIENT_SECRET,
        "code": code,
        "grant_type": "authorization_code",
        "redirect_uri": f"{settings.FRONTEND_URL}/auth/google/callback"
    }
    
    token_response = requests.post(token_url, data=token_data)
    token_json = token_response.json()
    
    if "access_token" not in token_json:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to get access token from Google"
        )
    
    # Get user info from Google
    user_info = get_google_user_info(token_json["access_token"])
    if not user_info:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to get user info from Google"
        )
    
    # Check if user exists in database
    result = await db.execute(select(User).filter(User.google_id == user_info["id"]))
    user = result.scalars().first()
    
    # If user doesn't exist, create a new one
    if not user:
        # Check if email is already registered
        result = await db.execute(select(User).filter(User.email == user_info["email"]))
        existing_user = result.scalars().first()
        
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered with a different authentication method"
            )
        
        user = User(
            username=user_info["name"],
            email=user_info["email"],
            google_id=user_info["id"]
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
    
    # Create access token
    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}