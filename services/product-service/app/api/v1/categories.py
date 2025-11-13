"""Category API Endpoints"""
from uuid import UUID
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from ...infrastructure.persistence.database import get_db
from ...infrastructure.persistence.repositories.category_repository_impl import CategoryRepositoryImpl
from ...application.use_cases.create_category import CreateCategoryUseCase, CreateCategoryCommand

router = APIRouter(prefix="/api/v1/categories", tags=["categories"])


# DTOs
class CreateCategoryRequest(BaseModel):
    name: str
    description: Optional[str] = None
    parent_id: Optional[UUID] = None
    display_order: int = 0


class CategoryResponse(BaseModel):
    category_id: UUID
    name: str
    slug: str
    description: Optional[str]
    parent_id: Optional[UUID]
    display_order: int
    is_active: bool


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=CategoryResponse)
async def create_category(
    request: CreateCategoryRequest,
    db: AsyncSession = Depends(get_db)
):
    """Create a new category."""
    try:
        category_repo = CategoryRepositoryImpl(db)
        use_case = CreateCategoryUseCase(category_repo)
        
        command = CreateCategoryCommand(
            name=request.name,
            description=request.description,
            parent_id=request.parent_id,
            display_order=request.display_order
        )
        
        result = await use_case.execute(command)
        
        # Get full category
        category = await category_repo.find_by_id(result.category_id)
        
        return CategoryResponse(
            category_id=category.id,
            name=category.name,
            slug=category.slug,
            description=category.description,
            parent_id=category.parent_id,
            display_order=category.display_order,
            is_active=category.is_active
        )
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/{category_id}", response_model=CategoryResponse)
async def get_category(
    category_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get category by ID."""
    category_repo = CategoryRepositoryImpl(db)
    category = await category_repo.find_by_id(category_id)
    
    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    
    return CategoryResponse(
        category_id=category.id,
        name=category.name,
        slug=category.slug,
        description=category.description,
        parent_id=category.parent_id,
        display_order=category.display_order,
        is_active=category.is_active
    )


@router.get("/", response_model=List[CategoryResponse])
async def list_categories(
    active_only: bool = True,
    db: AsyncSession = Depends(get_db)
):
    """List all categories."""
    category_repo = CategoryRepositoryImpl(db)
    categories = await category_repo.find_all(active_only=active_only)
    
    return [
        CategoryResponse(
            category_id=cat.id,
            name=cat.name,
            slug=cat.slug,
            description=cat.description,
            parent_id=cat.parent_id,
            display_order=cat.display_order,
            is_active=cat.is_active
        )
        for cat in categories
    ]

