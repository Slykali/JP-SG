#!/bin/bash
# Create .env file with Supabase credentials

cat > .env << 'EOF'
USE_SUPABASE=true
SUPABASE_URL=https://puaoqerutmhupcnqmqzq.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InB1YW9xZXJ1dG1odXBjbnFtcXpxIiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTc2OTk3MTAzNSwiZXhwIjoyMDg1NTQ3MDM1fQ.q9gflJrF_A0iwnxgzNhkZ-0D3aZB8OHH2bgZqJAeJxQ
EOF

echo "✓ .env dosyası oluşturuldu!"
cat .env
