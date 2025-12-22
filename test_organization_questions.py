"""Test script for organization-related questions in the chatbot.

This script tests the chatbot's ability to retrieve and answer questions
about the organization (Le Bruder E&C) from internal documents.
"""

import asyncio
import os
import sys
from pathlib import Path
from typing import Dict, Any, List

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from langchain_core.messages import HumanMessage
from src.langchain_chatbot.graph_multi_agent import create_multi_agent_rag_graph


# Test questions about the organization
ORGANIZATION_QUESTIONS = [
    {
        "question": "Công ty Le Bruder E&C là gì?",
        "expected_keywords": ["Le Bruder", "xây dựng", "kỹ thuật"],
        "category": "basic_info"
    },
    {
        "question": "Địa chỉ của công ty Le Bruder E&C ở đâu?",
        "expected_keywords": ["địa chỉ", "Mỹ Đình", "Hà Nội"],
        "category": "contact_info"
    },
    {
        "question": "Le Bruder E&C hoạt động trong lĩnh vực nào?",
        "expected_keywords": ["xây dựng", "nội thất", "ngoại thất", "nhà thông minh"],
        "category": "business_areas"
    },
    {
        "question": "Hệ sinh thái liên kết của Le Bruder E&C gồm những gì?",
        "expected_keywords": ["Baumarkt", "Le Bruder Hồng Thái", "hệ sinh thái"],
        "category": "ecosystem"
    },
    {
        "question": "Lợi thế cạnh tranh của Le Bruder E&C là gì?",
        "expected_keywords": ["Horiuchi", "Nhật Bản", "FastHub", "AI", "chân giá trị"],
        "category": "competitive_advantages"
    },
    {
        "question": "Số điện thoại liên hệ của công ty là gì?",
        "expected_keywords": ["097 710 3488", "liên hệ"],
        "category": "contact_info"
    },
    {
        "question": "Le Bruder E&C hợp tác với công ty nào từ Nhật Bản?",
        "expected_keywords": ["Horiuchi", "Nhật Bản", "11/2025"],
        "category": "partnerships"
    },
    {
        "question": "Công ty có những giải pháp công nghệ nào?",
        "expected_keywords": ["FastHub", "AI", "nhà thông minh", "4.0"],
        "category": "technology"
    },
    {
        "question": "Tóm tắt về Le Bruder E&C",
        "expected_keywords": ["nhà thầu", "xây dựng", "Hà Nội", "Baumarkt"],
        "category": "summary"
    },
    {
        "question": "Email liên hệ của công ty là gì?",
        "expected_keywords": ["info@lebruder.com", "email"],
        "category": "contact_info"
    }
]


class OrganizationQuestionTester:
    """Test organization-related questions."""
    
    def __init__(self):
        """Initialize the tester."""
        self.graph = None
        self.results: List[Dict[str, Any]] = []
        
    async def setup(self):
        """Set up the test environment."""
        print("=" * 80)
        print("Setting up test environment...")
        print("=" * 80)
        
        try:
            # Check for API key
            api_key = os.getenv("GOOGLE_API_KEY")
            if not api_key:
                try:
                    from dotenv import load_dotenv
                    load_dotenv()
                    api_key = os.getenv("GOOGLE_API_KEY")
                except ImportError:
                    pass
            
            if not api_key:
                raise ValueError(
                    "GOOGLE_API_KEY not found. Please set it as an environment variable:\n"
                    "export GOOGLE_API_KEY='your-key'"
                )
            
            # Create graph
            print("Creating multi-agent RAG graph...")
            self.graph = create_multi_agent_rag_graph()
            print("✅ Graph created successfully")
            
            # Check if document folder exists
            doc_folder = Path("./document/QuanLyDuAn")
            if not doc_folder.exists():
                print(f"⚠️  Warning: Document folder not found at {doc_folder}")
                print("   The chatbot may not be able to retrieve organization information.")
            else:
                print(f"✅ Document folder found at {doc_folder}")
            
            print("\n" + "=" * 80)
            print("Test environment ready!")
            print("=" * 80 + "\n")
            
        except Exception as e:
            print(f"❌ Error setting up test environment: {e}")
            import traceback
            traceback.print_exc()
            raise
    
    def check_answer_quality(
        self,
        answer: str,
        expected_keywords: List[str],
        retrieved_docs: List[Any]
    ) -> Dict[str, Any]:
        """Check the quality of the answer.
        
        Args:
            answer: The generated answer
            expected_keywords: Keywords that should appear in the answer
            retrieved_docs: Retrieved documents
            
        Returns:
            Quality metrics
        """
        answer_lower = answer.lower()
        
        # Check for expected keywords
        found_keywords = []
        missing_keywords = []
        for keyword in expected_keywords:
            if keyword.lower() in answer_lower:
                found_keywords.append(keyword)
            else:
                missing_keywords.append(keyword)
        
        # Calculate keyword coverage
        keyword_coverage = len(found_keywords) / len(expected_keywords) if expected_keywords else 0
        
        # Check answer length
        answer_length = len(answer)
        has_sufficient_length = answer_length >= 50
        
        # Check if documents were retrieved
        has_documents = len(retrieved_docs) > 0
        
        # Overall score (0-1)
        overall_score = (
            keyword_coverage * 0.5 +  # 50% weight on keywords
            (1.0 if has_sufficient_length else 0.3) * 0.2 +  # 20% weight on length
            (1.0 if has_documents else 0.0) * 0.3  # 30% weight on document retrieval
        )
        
        return {
            "keyword_coverage": keyword_coverage,
            "found_keywords": found_keywords,
            "missing_keywords": missing_keywords,
            "answer_length": answer_length,
            "has_sufficient_length": has_sufficient_length,
            "has_documents": has_documents,
            "num_documents": len(retrieved_docs),
            "overall_score": overall_score,
            "passed": overall_score >= 0.5  # Pass if score >= 50%
        }
    
    async def test_question(self, test_case: Dict[str, Any]) -> Dict[str, Any]:
        """Test a single question.
        
        Args:
            test_case: Test case with question and expected keywords
            
        Returns:
            Test result
        """
        question = test_case["question"]
        expected_keywords = test_case["expected_keywords"]
        category = test_case["category"]
        
        print(f"\n{'=' * 80}")
        print(f"📝 Testing Question: {question}")
        print(f"   Category: {category}")
        print(f"   Expected Keywords: {', '.join(expected_keywords)}")
        print(f"{'=' * 80}")
        
        try:
            # Prepare state
            state = {
                "messages": [HumanMessage(content=question)],
                "query": question
            }
            
            # Run through graph
            print("   🔄 Processing through graph...")
            result = await self.graph.ainvoke(state)
            
            # Extract results
            answer = result.get("answer", "")
            retrieved_docs = result.get("aggregated_results", [])
            sources = result.get("sources", [])
            
            # Check quality
            quality = self.check_answer_quality(answer, expected_keywords, retrieved_docs)
            
            # Print results
            print(f"\n   📊 Results:")
            print(f"      Answer Length: {quality['answer_length']} characters")
            print(f"      Keyword Coverage: {quality['keyword_coverage']:.1%}")
            print(f"      Found Keywords: {', '.join(quality['found_keywords']) if quality['found_keywords'] else 'None'}")
            if quality['missing_keywords']:
                print(f"      Missing Keywords: {', '.join(quality['missing_keywords'])}")
            print(f"      Documents Retrieved: {quality['num_documents']}")
            print(f"      Overall Score: {quality['overall_score']:.1%}")
            
            # Print answer preview
            answer_preview = answer[:200] + "..." if len(answer) > 200 else answer
            print(f"\n   💬 Answer Preview:")
            print(f"      {answer_preview}")
            
            # Print sources
            if sources:
                print(f"\n   📚 Sources ({len(sources)}):")
                for i, source in enumerate(sources[:3], 1):  # Show first 3 sources
                    source_info = source.get("source", "Unknown") if isinstance(source, dict) else str(source)
                    print(f"      {i}. {source_info}")
            
            # Determine pass/fail
            status = "✅ PASS" if quality['passed'] else "❌ FAIL"
            print(f"\n   {status}")
            
            return {
                "question": question,
                "category": category,
                "answer": answer,
                "retrieved_docs": len(retrieved_docs),
                "sources": len(sources),
                "quality": quality,
                "status": "pass" if quality['passed'] else "fail",
                "error": None
            }
            
        except Exception as e:
            print(f"\n   ❌ Error: {e}")
            import traceback
            traceback.print_exc()
            
            return {
                "question": question,
                "category": category,
                "answer": "",
                "retrieved_docs": 0,
                "sources": 0,
                "quality": {
                    "overall_score": 0.0,
                    "passed": False
                },
                "status": "error",
                "error": str(e)
            }
    
    async def run_all_tests(self):
        """Run all test questions."""
        print("\n" + "=" * 80)
        print("🚀 Starting Organization Question Tests")
        print("=" * 80)
        
        await self.setup()
        
        print(f"\n📋 Running {len(ORGANIZATION_QUESTIONS)} test questions...\n")
        
        # Run each test
        for i, test_case in enumerate(ORGANIZATION_QUESTIONS, 1):
            print(f"\n[{i}/{len(ORGANIZATION_QUESTIONS)}]")
            result = await self.test_question(test_case)
            self.results.append(result)
            
            # Small delay between tests
            await asyncio.sleep(1)
        
        # Print summary
        self.print_summary()
    
    def print_summary(self):
        """Print test summary."""
        print("\n" + "=" * 80)
        print("📊 TEST SUMMARY")
        print("=" * 80)
        
        total = len(self.results)
        passed = sum(1 for r in self.results if r["status"] == "pass")
        failed = sum(1 for r in self.results if r["status"] == "fail")
        errors = sum(1 for r in self.results if r["status"] == "error")
        
        print(f"\nTotal Tests: {total}")
        print(f"✅ Passed: {passed} ({passed/total*100:.1f}%)")
        print(f"❌ Failed: {failed} ({failed/total*100:.1f}%)")
        print(f"⚠️  Errors: {errors} ({errors/total*100:.1f}%)")
        
        # Average scores
        scores = [r["quality"]["overall_score"] for r in self.results if r["status"] != "error"]
        if scores:
            avg_score = sum(scores) / len(scores)
            print(f"\nAverage Score: {avg_score:.1%}")
        
        # Category breakdown
        print("\n📈 Results by Category:")
        categories = {}
        for result in self.results:
            cat = result["category"]
            if cat not in categories:
                categories[cat] = {"total": 0, "passed": 0, "failed": 0, "errors": 0}
            categories[cat]["total"] += 1
            if result["status"] == "pass":
                categories[cat]["passed"] += 1
            elif result["status"] == "fail":
                categories[cat]["failed"] += 1
            else:
                categories[cat]["errors"] += 1
        
        for cat, stats in categories.items():
            pass_rate = stats["passed"] / stats["total"] * 100 if stats["total"] > 0 else 0
            print(f"   {cat}: {stats['passed']}/{stats['total']} passed ({pass_rate:.1f}%)")
        
        # Failed tests
        failed_tests = [r for r in self.results if r["status"] == "fail"]
        if failed_tests:
            print("\n❌ Failed Tests:")
            for result in failed_tests:
                print(f"   - {result['question']}")
                print(f"     Score: {result['quality']['overall_score']:.1%}")
                if result['quality']['missing_keywords']:
                    print(f"     Missing: {', '.join(result['quality']['missing_keywords'])}")
        
        # Error tests
        error_tests = [r for r in self.results if r["status"] == "error"]
        if error_tests:
            print("\n⚠️  Tests with Errors:")
            for result in error_tests:
                print(f"   - {result['question']}")
                print(f"     Error: {result['error']}")
        
        print("\n" + "=" * 80)
        
        # Overall assessment
        if passed == total:
            print("🎉 All tests passed!")
        elif passed / total >= 0.7:
            print("✅ Most tests passed. Some improvements needed.")
        elif passed / total >= 0.5:
            print("⚠️  About half the tests passed. Review retrieval and indexing.")
        else:
            print("❌ Most tests failed. Check document indexing and retrieval setup.")
        
        print("=" * 80 + "\n")


async def main():
    """Main entry point."""
    tester = OrganizationQuestionTester()
    await tester.run_all_tests()


if __name__ == "__main__":
    asyncio.run(main())

