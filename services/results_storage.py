import json
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import logging
import os

logger = logging.getLogger(__name__)


class ResultsStorage:
    """
    Service to store and retrieve analysis results
    Provides dashboard data and historical tracking
    """
    
    def __init__(self, db_path: str = "analysis_results.db"):
        """Initialize the results storage with SQLite database"""
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the database with required tables"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Create analysis_results table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS analysis_results (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        input_text TEXT,
                        input_type TEXT,
                        final_verdict TEXT,
                        overall_confidence REAL,
                        analysis_details TEXT,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                        user_id TEXT DEFAULT 'anonymous'
                    )
                ''')
                
                # Create dashboard_stats table for aggregated data
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS dashboard_stats (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        date DATE,
                        total_analyses INTEGER DEFAULT 0,
                        fake_count INTEGER DEFAULT 0,
                        real_count INTEGER DEFAULT 0,
                        questionable_count INTEGER DEFAULT 0,
                        needs_verification_count INTEGER DEFAULT 0,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                conn.commit()
                logger.info("Database initialized successfully")
                
        except Exception as e:
            logger.error(f"Error initializing database: {str(e)}")
            raise
    
    def store_analysis_result(self, result: Dict, user_id: str = 'anonymous') -> int:
        """
        Store analysis result in database
        
        Args:
            result: Analysis result dictionary
            user_id: User identifier
            
        Returns:
            Result ID
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT INTO analysis_results 
                    (input_text, input_type, final_verdict, overall_confidence, analysis_details, user_id)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    result.get('input_text', ''),
                    result.get('input_type', 'text'),
                    result.get('final_verdict', 'UNKNOWN'),
                    result.get('overall_confidence', 0.0),
                    json.dumps(result.get('analysis_details', {})),
                    user_id
                ))
                
                result_id = cursor.lastrowid
                
                # Update daily stats
                self._update_daily_stats(cursor, result.get('final_verdict', 'UNKNOWN'))
                
                conn.commit()
                logger.info(f"Analysis result stored with ID: {result_id}")
                return result_id
                
        except Exception as e:
            logger.error(f"Error storing analysis result: {str(e)}")
            raise
    
    def _update_daily_stats(self, cursor, verdict: str):
        """Update daily statistics"""
        today = datetime.now().date()
        
        # Check if stats exist for today
        cursor.execute('SELECT id FROM dashboard_stats WHERE date = ?', (today,))
        existing = cursor.fetchone()
        
        if existing:
            # Update existing stats
            cursor.execute('''
                UPDATE dashboard_stats 
                SET total_analyses = total_analyses + 1,
                    fake_count = fake_count + ?,
                    real_count = real_count + ?,
                    questionable_count = questionable_count + ?,
                    needs_verification_count = needs_verification_count + ?
                WHERE date = ?
            ''', (
                1 if verdict == 'LIKELY_FAKE' else 0,
                1 if verdict == 'LIKELY_RELIABLE' else 0,
                1 if verdict == 'QUESTIONABLE' else 0,
                1 if verdict == 'NEEDS_VERIFICATION' else 0,
                today
            ))
        else:
            # Create new stats entry
            cursor.execute('''
                INSERT INTO dashboard_stats 
                (date, total_analyses, fake_count, real_count, questionable_count, needs_verification_count)
                VALUES (?, 1, ?, ?, ?, ?)
            ''', (
                today,
                1 if verdict == 'LIKELY_FAKE' else 0,
                1 if verdict == 'LIKELY_RELIABLE' else 0,
                1 if verdict == 'QUESTIONABLE' else 0,
                1 if verdict == 'NEEDS_VERIFICATION' else 0
            ))
    
    def get_dashboard_data(self, days: int = 30) -> Dict:
        """
        Get dashboard data for the specified number of days
        
        Args:
            days: Number of days to retrieve data for
            
        Returns:
            Dashboard data dictionary
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Get overall statistics
                cursor.execute('''
                    SELECT 
                        COUNT(*) as total_analyses,
                        SUM(CASE WHEN final_verdict = 'LIKELY_FAKE' THEN 1 ELSE 0 END) as fake_count,
                        SUM(CASE WHEN final_verdict = 'LIKELY_RELIABLE' THEN 1 ELSE 0 END) as real_count,
                        SUM(CASE WHEN final_verdict = 'QUESTIONABLE' THEN 1 ELSE 0 END) as questionable_count,
                        SUM(CASE WHEN final_verdict = 'NEEDS_VERIFICATION' THEN 1 ELSE 0 END) as needs_verification_count
                    FROM analysis_results
                    WHERE timestamp >= datetime('now', '-{} days')
                '''.format(days))
                
                overall_stats = cursor.fetchone()
                
                # Get timeline data
                cursor.execute('''
                    SELECT 
                        date,
                        total_analyses,
                        fake_count,
                        real_count,
                        questionable_count,
                        needs_verification_count
                    FROM dashboard_stats
                    WHERE date >= date('now', '-{} days')
                    ORDER BY date
                '''.format(days))
                
                timeline_data = cursor.fetchall()
                
                # Get recent analyses
                cursor.execute('''
                    SELECT 
                        id,
                        input_text,
                        input_type,
                        final_verdict,
                        overall_confidence,
                        timestamp
                    FROM analysis_results
                    ORDER BY timestamp DESC
                    LIMIT 10
                ''')
                
                recent_analyses = cursor.fetchall()
                
                return {
                    'overall_stats': {
                        'total_analyses': overall_stats[0] or 0,
                        'fake_count': overall_stats[1] or 0,
                        'real_count': overall_stats[2] or 0,
                        'questionable_count': overall_stats[3] or 0,
                        'needs_verification_count': overall_stats[4] or 0
                    },
                    'timeline_data': [
                        {
                            'date': row[0],
                            'total_analyses': row[1],
                            'fake_count': row[2],
                            'real_count': row[3],
                            'questionable_count': row[4],
                            'needs_verification_count': row[5]
                        }
                        for row in timeline_data
                    ],
                    'recent_analyses': [
                        {
                            'id': row[0],
                            'input_text': row[1][:100] + "..." if len(row[1]) > 100 else row[1],
                            'input_type': row[2],
                            'final_verdict': row[3],
                            'overall_confidence': row[4],
                            'timestamp': row[5]
                        }
                        for row in recent_analyses
                    ]
                }
                
        except Exception as e:
            logger.error(f"Error getting dashboard data: {str(e)}")
            return {
                'overall_stats': {
                    'total_analyses': 0,
                    'fake_count': 0,
                    'real_count': 0,
                    'questionable_count': 0,
                    'needs_verification_count': 0
                },
                'timeline_data': [],
                'recent_analyses': []
            }
    
    def get_analysis_by_id(self, analysis_id: int) -> Optional[Dict]:
        """
        Get analysis result by ID
        
        Args:
            analysis_id: Analysis result ID
            
        Returns:
            Analysis result or None
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT input_text, input_type, final_verdict, overall_confidence, 
                           analysis_details, timestamp, user_id
                    FROM analysis_results
                    WHERE id = ?
                ''', (analysis_id,))
                
                result = cursor.fetchone()
                
                if result:
                    return {
                        'id': analysis_id,
                        'input_text': result[0],
                        'input_type': result[1],
                        'final_verdict': result[2],
                        'overall_confidence': result[3],
                        'analysis_details': json.loads(result[4]) if result[4] else {},
                        'timestamp': result[5],
                        'user_id': result[6]
                    }
                
                return None
                
        except Exception as e:
            logger.error(f"Error getting analysis by ID: {str(e)}")
            return None
    
    def get_user_analyses(self, user_id: str, limit: int = 50) -> List[Dict]:
        """
        Get analyses for a specific user
        
        Args:
            user_id: User identifier
            limit: Maximum number of results
            
        Returns:
            List of user analyses
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT id, input_text, input_type, final_verdict, overall_confidence, timestamp
                    FROM analysis_results
                    WHERE user_id = ?
                    ORDER BY timestamp DESC
                    LIMIT ?
                ''', (user_id, limit))
                
                results = cursor.fetchall()
                
                return [
                    {
                        'id': row[0],
                        'input_text': row[1][:100] + "..." if len(row[1]) > 100 else row[1],
                        'input_type': row[2],
                        'final_verdict': row[3],
                        'overall_confidence': row[4],
                        'timestamp': row[5]
                    }
                    for row in results
                ]
                
        except Exception as e:
            logger.error(f"Error getting user analyses: {str(e)}")
            return []
    
    def cleanup_old_data(self, days: int = 90):
        """
        Clean up old analysis data
        
        Args:
            days: Number of days to keep data
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Delete old analysis results
                cursor.execute('''
                    DELETE FROM analysis_results
                    WHERE timestamp < datetime('now', '-{} days')
                '''.format(days))
                
                # Delete old dashboard stats
                cursor.execute('''
                    DELETE FROM dashboard_stats
                    WHERE date < date('now', '-{} days')
                '''.format(days))
                
                conn.commit()
                logger.info(f"Cleaned up data older than {days} days")
                
        except Exception as e:
            logger.error(f"Error cleaning up old data: {str(e)}")
