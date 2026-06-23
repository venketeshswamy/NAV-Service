from flask import Flask, request, Response
import requests
import re

app = Flask(__name__)

AMFI_URL = "https://portal.amfiindia.com/spages/NAVAll.txt"

def get_nav_by_isin(target_isin):
    try:
        # Fetch the plain text data from AMFI
        response = requests.get(AMFI_URL, timeout=10)
        if response.status_code != 200:
            return "Error: AMFI source unavailable"
        
        # Split the text by lines
        lines = response.text.split('\n')
        
        for line in lines:
            # AMFI data is semicolon-separated
            parts = line.strip().split(';')
            
            # Scheme data lines usually have 6 or more parts, and ISIN is typically at index 1 or 2
            if len(parts) >= 5:
                # Clean up whitespace
                isin_div_growth = parts[1].strip()
                isin_div_reinv = parts[2].strip()
                nav = parts[4].strip()
                
                # Check if our target ISIN matches either of the ISIN fields
                if target_isin == isin_div_growth or target_isin == isin_div_reinv:
                    # Validate if NAV is a proper number
                    if nav and not re.search('[a-zA-Z]', nav):
                        return nav
                        
        return "ISIN not found"
    except Exception as e:
        return f"Error: {str(e)}"

@app.route('/<isin>')
def fetch_nav(isin):
    # Get the NAV string
    nav_value = get_nav_by_isin(isin.strip().upper())
    
    # Return as plain text so Excel can parse it cleanly
    return Response(nav_value, mimetype='text/plain')

if __name__ == '__main__':
    # Run the app (locally or on a server)
    app.run(host='0.0.0.0', port=5000)
