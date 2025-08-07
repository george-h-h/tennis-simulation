# AI Assistant Context 🤖

**For AI Assistants starting work on this Tennis Simulation project**

## 📋 **Project Quick Facts**
- **Type**: Tennis match simulation with point-by-point tracking
- **Tech**: Python 3.8+ Flask backend, Vanilla JS frontend, PostgreSQL
- **Main URLs**: `http://127.0.0.1:5001/matches` (match center), `/players`, `/dashboard`
- **Key Command**: `./dev-helper.sh status` (check before starting work)

## 🎯 **Common User Requests & Solutions**

### "Match breakdown isn't showing content"
**Solution Path**:
1. Check browser console for JS errors
2. Verify `frontend/js/MatchManager.js` → `viewMatchDetails()` method
3. Test API endpoint: `GET /api/matches/{id}` returns detailed data
4. Check `backend/services/match_service.py` → `get_match_by_id()` loads sets

### "Start the server to test something"
**Preferred Method**:
```bash
./dev-helper.sh status    # Check what's running first
./dev-helper.sh start     # Start server safely
```

### "Database issues" or "No data showing"
**Debug Path**:
1. `./dev-helper.sh status` (check PostgreSQL)
2. `python3 debug_tiebreak.py` (check data integrity)
3. `python3 scripts/create_sample_players.py` (create test data)

## 🔧 **Key Files for Different Issues**

| Issue Type | Primary Files |
|------------|---------------|
| **Frontend Display** | `frontend/js/MatchManager.js`, `matches.html` |
| **API Problems** | `backend/routes/match_routes.py`, `backend/services/match_service.py` |
| **Database Issues** | `backend/config/database.py`, `scripts/create_tables.py` |
| **Match Logic** | `backend/services/match_simulator.py`, `backend/models/match.py` |

## 🚨 **Critical "Don'ts"**
- ❌ Never use `python` (always `python3`)
- ❌ Don't start server without checking port conflicts
- ❌ Don't assume database is populated (check first)
- ❌ Don't edit files without understanding the data flow

## 📈 **Recent Changes (Reference for New Contexts)**
- **Aug 2025**: Fixed match breakdown display issues
  - Point-by-point tab now shows by default
  - Backend APIs now return detailed game data
  - Added debugging logs and better error handling
- **Aug 2025**: Added development helper tools
  - `./dev-helper.sh` for environment management
  - `DEVELOPMENT_GUIDE.md` for detailed instructions

## 🎮 **Quick Test Workflow**
```bash
# 1. Check environment
./dev-helper.sh status

# 2. Start server if needed
./dev-helper.sh start

# 3. Test in browser
# Visit: http://127.0.0.1:5001/matches
# Click "View Details" on any match
# Verify "POINT BY POINT" tab shows content

# 4. Debug if issues
# Check browser console
# Run: python3 debug_tiebreak.py
```

## 💬 **How to Help the User Effectively**
1. **Always** reference this file and `DEVELOPMENT_GUIDE.md` first
2. Use the standardized commands and workflows
3. Check the "Recent Changes" section to avoid re-solving solved problems
4. Focus on the actual problem rather than environment setup
5. Provide specific file locations and methods to investigate

---
**Last Updated**: August 2025  
**For**: Tennis Simulation Project by george-h-h
