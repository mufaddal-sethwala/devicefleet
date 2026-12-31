"""LLM service for log analysis and summarization."""

import asyncio
import logging
from typing import Optional, Protocol

import httpx

from app.config import get_settings

logger = logging.getLogger(__name__)


class LLMProvider(Protocol):
    """Protocol for LLM providers."""
    
    async def summarize(self, text: str, max_tokens: int = 500) -> str:
        """Generate a summary of the given text."""
        ...
    
    async def analyze_error(self, error_log: str) -> str:
        """Analyze an error log and provide insights."""
        ...


class MockLLMProvider:
    """Mock LLM provider for when real LLM is not available.
    
    Provides simple rule-based summaries for demo purposes.
    """

    async def summarize(self, text: str, max_tokens: int = 500) -> str:
        """Generate a mock summary."""
        await asyncio.sleep(0.1)  # Simulate API call
        
        # Simple keyword-based summary
        lines = text.strip().split("\n")
        error_count = sum(1 for line in lines if "error" in line.lower())
        warn_count = sum(1 for line in lines if "warn" in line.lower())
        
        summary_parts = []
        
        if error_count > 0:
            summary_parts.append(f"Found {error_count} error(s)")
        if warn_count > 0:
            summary_parts.append(f"Found {warn_count} warning(s)")
        
        if not summary_parts:
            summary_parts.append("No significant issues detected")
        
        summary_parts.append(f"Total lines analyzed: {len(lines)}")
        
        return ". ".join(summary_parts) + "."

    async def analyze_error(self, error_log: str) -> str:
        """Generate a mock error analysis."""
        await asyncio.sleep(0.1)
        
        # Look for common error patterns
        analysis_parts = []
        
        lower_log = error_log.lower()
        
        if "nullpointerexception" in lower_log:
            analysis_parts.append("Null pointer exception detected - check for uninitialized objects")
        if "outofmemory" in lower_log:
            analysis_parts.append("Memory issue detected - consider optimizing memory usage")
        if "timeout" in lower_log:
            analysis_parts.append("Timeout detected - check network connectivity or increase timeout values")
        if "permission" in lower_log:
            analysis_parts.append("Permission issue detected - verify app permissions are granted")
        if "not found" in lower_log:
            analysis_parts.append("Resource not found - check file paths and package names")
        
        if not analysis_parts:
            analysis_parts.append("General error detected - review the full log for details")
        
        return " | ".join(analysis_parts)


class OllamaProvider:
    """LLM provider using Ollama for local LLM inference."""

    def __init__(self, base_url: str, model: str):
        """Initialize Ollama provider.
        
        Args:
            base_url: Ollama API base URL.
            model: Model name to use.
        """
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.client = httpx.AsyncClient(timeout=60.0)

    async def summarize(self, text: str, max_tokens: int = 500) -> str:
        """Generate a summary using Ollama."""
        prompt = f"""Summarize the following log output concisely. Focus on:
1. Key events and their outcomes
2. Any errors or warnings
3. Overall status

Log:
{text[:4000]}

Summary:"""

        try:
            response = await self.client.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "num_predict": max_tokens,
                        "temperature": 0.3,
                    },
                },
            )
            response.raise_for_status()
            data = response.json()
            return data.get("response", "").strip()
        except Exception as e:
            logger.error(f"Ollama summarization failed: {e}")
            # Fallback to mock
            mock = MockLLMProvider()
            return await mock.summarize(text, max_tokens)

    async def analyze_error(self, error_log: str) -> str:
        """Analyze error log using Ollama."""
        prompt = f"""Analyze the following error log and provide:
1. The root cause of the error
2. Suggested fixes
3. Severity assessment

Error Log:
{error_log[:4000]}

Analysis:"""

        try:
            response = await self.client.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "num_predict": 500,
                        "temperature": 0.3,
                    },
                },
            )
            response.raise_for_status()
            data = response.json()
            return data.get("response", "").strip()
        except Exception as e:
            logger.error(f"Ollama error analysis failed: {e}")
            mock = MockLLMProvider()
            return await mock.analyze_error(error_log)


class LLMService:
    """Service for LLM-powered log analysis and summarization.
    
    Supports multiple LLM backends through a provider interface,
    with Ollama for local inference and a mock provider for demos.
    """

    def __init__(self):
        """Initialize the LLM service."""
        self.settings = get_settings()
        self._provider: Optional[LLMProvider] = None

    @property
    def provider(self) -> LLMProvider:
        """Get or create the LLM provider."""
        if self._provider is None:
            if self.settings.llm_enabled:
                self._provider = OllamaProvider(
                    base_url=self.settings.ollama_base_url,
                    model=self.settings.ollama_model,
                )
            else:
                self._provider = MockLLMProvider()
        return self._provider

    async def summarize_job_logs(self, logs: str) -> str:
        """Summarize job execution logs.
        
        Args:
            logs: Raw log output from job execution.
            
        Returns:
            Human-readable summary of the logs.
        """
        if not logs.strip():
            return "No logs to summarize."
        
        return await self.provider.summarize(logs)

    async def analyze_failure(self, error_log: str) -> str:
        """Analyze a job failure and provide insights.
        
        Args:
            error_log: Error log from failed job.
            
        Returns:
            Analysis with potential causes and fixes.
        """
        if not error_log.strip():
            return "No error information available."
        
        return await self.provider.analyze_error(error_log)

    async def generate_job_report(
        self,
        job_name: str,
        status: str,
        duration_seconds: float,
        logs: str,
        error_message: Optional[str] = None,
    ) -> str:
        """Generate a comprehensive job report.
        
        Args:
            job_name: Name of the job.
            status: Job completion status.
            duration_seconds: Execution time.
            logs: Job logs.
            error_message: Optional error message.
            
        Returns:
            Formatted job report.
        """
        report_parts = [
            f"## Job Report: {job_name}",
            f"**Status:** {status}",
            f"**Duration:** {duration_seconds:.1f} seconds",
            "",
        ]
        
        if error_message:
            analysis = await self.analyze_failure(error_message)
            report_parts.extend([
                "### Error Analysis",
                analysis,
                "",
            ])
        
        summary = await self.summarize_job_logs(logs)
        report_parts.extend([
            "### Log Summary",
            summary,
        ])
        
        return "\n".join(report_parts)

    async def is_llm_available(self) -> bool:
        """Check if the configured LLM is available."""
        if not self.settings.llm_enabled:
            return False
        
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{self.settings.ollama_base_url}/api/tags")
                return response.status_code == 200
        except Exception:
            return False
