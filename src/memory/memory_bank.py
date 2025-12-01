"""
Memory Bank for persistent storage of research data and context.
Implements context compaction for long prompts and research history tracking.
"""

import json
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, asdict, field
from datetime import datetime
from collections import deque

from ..config import settings, get_logger

logger = get_logger(__name__)


@dataclass
class MemoryItem:
    """Individual memory item."""
    id: str
    timestamp: str
    category: str
    content: Dict[str, Any]
    importance: float = 1.0
    metadata: Dict[str, Any] = field(default_factory=dict)


class MemoryBank:
    """
    Persistent memory storage with context compaction.
    Stores research history and provides intelligent retrieval.
    """
    
    def __init__(self, max_items: Optional[int] = None):
        """
        Initialize memory bank.
        
        Args:
            max_items: Maximum number of items to store (default from settings)
        """
        self.max_items = max_items or settings.max_memory_items
        self.memories: deque = deque(maxlen=self.max_items)
        self.index: Dict[str, MemoryItem] = {}
        self.category_index: Dict[str, List[str]] = {}
        
        logger.info(f"Memory bank initialized", max_items=self.max_items)
    
    def store(
        self,
        category: str,
        content: Dict[str, Any],
        importance: float = 1.0,
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Store a memory item.
        
        Args:
            category: Category of memory (market_research, competitor, etc.)
            content: Memory content
            importance: Importance score (0.0-1.0)
            metadata: Optional metadata
            
        Returns:
            Memory item ID
        """
        # Generate unique ID
        memory_id = f"{category}_{datetime.now().strftime('%Y%m%d%H%M%S%f')}"
        
        # Create memory item
        memory = MemoryItem(
            id=memory_id,
            timestamp=datetime.now().isoformat(),
            category=category,
            content=content,
            importance=importance,
            metadata=metadata or {}
        )
        
        # Store in deque and index
        self.memories.append(memory)
        self.index[memory_id] = memory
        
        # Update category index
        if category not in self.category_index:
            self.category_index[category] = []
        self.category_index[category].append(memory_id)
        
        logger.info(
            f"Memory stored",
            id=memory_id,
            category=category,
            importance=importance
        )
        
        return memory_id
    
    def retrieve(self, memory_id: str) -> Optional[MemoryItem]:
        """Retrieve a specific memory by ID."""
        return self.index.get(memory_id)
    
    def retrieve_by_category(
        self,
        category: str,
        limit: Optional[int] = None
    ) -> List[MemoryItem]:
        """
        Retrieve memories by category.
        
        Args:
            category: Category to retrieve
            limit: Maximum number of items to return
            
        Returns:
            List of memory items
        """
        memory_ids = self.category_index.get(category, [])
        
        if limit:
            memory_ids = memory_ids[-limit:]
        
        memories = [self.index[mid] for mid in memory_ids if mid in self.index]
        
        logger.info(
            f"Retrieved memories by category",
            category=category,
            count=len(memories)
        )
        
        return memories
    
    def retrieve_recent(self, limit: int = 10) -> List[MemoryItem]:
        """Retrieve most recent memories."""
        recent = list(self.memories)[-limit:]
        
        logger.info(f"Retrieved recent memories", count=len(recent))
        
        return recent
    
    def retrieve_important(
        self,
        threshold: float = 0.7,
        limit: Optional[int] = None
    ) -> List[MemoryItem]:
        """
        Retrieve memories above importance threshold.
        
        Args:
            threshold: Minimum importance score
            limit: Maximum number of items to return
            
        Returns:
            List of important memory items
        """
        important = [
            m for m in self.memories
            if m.importance >= threshold
        ]
        
        # Sort by importance (descending)
        important.sort(key=lambda m: m.importance, reverse=True)
        
        if limit:
            important = important[:limit]
        
        logger.info(
            f"Retrieved important memories",
            threshold=threshold,
            count=len(important)
        )
        
        return important
    
    def compact_context(
        self,
        category: Optional[str] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        Compact memories into a context string.
        
        Args:
            category: Optional category filter
            max_tokens: Maximum tokens for context (default from settings)
            
        Returns:
            Compacted context string
        """
        if max_tokens is None:
            max_tokens = settings.context_window_size
        
        # Get relevant memories
        if category:
            memories = self.retrieve_by_category(category)
        else:
            memories = self.retrieve_important(threshold=0.5)
        
        # Build context with most important items first
        memories.sort(key=lambda m: m.importance, reverse=True)
        
        context_parts = []
        estimated_tokens = 0
        
        for memory in memories:
            # Estimate tokens (rough: 4 chars per token)
            memory_text = json.dumps(memory.content)
            memory_tokens = len(memory_text) // 4
            
            if estimated_tokens + memory_tokens > max_tokens:
                break
            
            context_parts.append(
                f"[{memory.category}] {memory.timestamp}:\n{memory_text}"
            )
            estimated_tokens += memory_tokens
        
        context = "\n\n".join(context_parts)
        
        logger.info(
            f"Context compacted",
            category=category,
            items=len(context_parts),
            estimated_tokens=estimated_tokens
        )
        
        return context
    
    def search(self, query: str, limit: int = 5) -> List[MemoryItem]:
        """
        Search memories by content.
        
        Args:
            query: Search query
            limit: Maximum results
            
        Returns:
            List of matching memory items
        """
        query_lower = query.lower()
        matches = []
        
        for memory in self.memories:
            # Simple text search in content
            content_str = json.dumps(memory.content).lower()
            if query_lower in content_str or query_lower in memory.category.lower():
                matches.append(memory)
        
        # Sort by importance
        matches.sort(key=lambda m: m.importance, reverse=True)
        
        logger.info(f"Memory search completed", query=query, matches=len(matches))
        
        return matches[:limit]
    
    def clear_category(self, category: str) -> int:
        """Clear all memories in a category."""
        if category not in self.category_index:
            return 0
        
        memory_ids = self.category_index[category]
        count = len(memory_ids)
        
        # Remove from index
        for mid in memory_ids:
            if mid in self.index:
                del self.index[mid]
        
        # Remove from category index
        del self.category_index[category]
        
        # Rebuild deque without removed items
        self.memories = deque(
            (m for m in self.memories if m.id not in memory_ids),
            maxlen=self.max_items
        )
        
        logger.info(f"Cleared category", category=category, count=count)
        
        return count
    
    def clear_all(self) -> None:
        """Clear all memories."""
        count = len(self.memories)
        
        self.memories.clear()
        self.index.clear()
        self.category_index.clear()
        
        logger.info(f"Cleared all memories", count=count)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get memory bank statistics."""
        return {
            "total_memories": len(self.memories),
            "categories": list(self.category_index.keys()),
            "category_counts": {
                cat: len(ids) for cat, ids in self.category_index.items()
            },
            "max_capacity": self.max_items,
            "utilization": len(self.memories) / self.max_items
        }
    
    def export_memories(self) -> List[Dict[str, Any]]:
        """Export all memories as JSON-serializable list."""
        return [asdict(m) for m in self.memories]
    
    def import_memories(self, memories_data: List[Dict[str, Any]]) -> int:
        """
        Import memories from exported data.
        
        Args:
            memories_data: List of memory dictionaries
            
        Returns:
            Number of memories imported
        """
        count = 0
        
        for data in memories_data:
            memory = MemoryItem(**data)
            self.memories.append(memory)
            self.index[memory.id] = memory
            
            if memory.category not in self.category_index:
                self.category_index[memory.category] = []
            self.category_index[memory.category].append(memory.id)
            
            count += 1
        
        logger.info(f"Imported memories", count=count)
        
        return count


# Create global memory bank instance
memory_bank = MemoryBank()
