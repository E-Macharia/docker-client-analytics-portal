const express = require('express');
const cors = require('cors');

const app = express();
const PORT = process.env.PORT || 5000;

app.use(cors());
app.use(express.json());

// Pre-seeded client data
let clients = [
  { id: "c1", name: "Acme Corp", revenue: 120000, churnRisk: 0.15, segment: "Enterprise", industry: "Tech", joinedDate: "2024-01-15", lastActive: "2026-06-10" },
  { id: "c2", name: "Globex Corporation", revenue: 85000, churnRisk: 0.45, segment: "Mid-Market", industry: "Finance", joinedDate: "2024-03-22", lastActive: "2026-06-15" },
  { id: "c3", name: "Initech LLC", revenue: 15000, churnRisk: 0.85, segment: "SMB", industry: "Tech", joinedDate: "2025-05-10", lastActive: "2026-05-20" },
  { id: "c4", name: "Umbrella Corp", revenue: 250000, churnRisk: 0.05, segment: "Enterprise", industry: "Healthcare", joinedDate: "2023-08-01", lastActive: "2026-06-16" },
  { id: "c5", name: "Veerdyne Co", revenue: 45000, churnRisk: 0.60, segment: "Mid-Market", industry: "Retail", joinedDate: "2024-11-12", lastActive: "2026-06-01" },
  { id: "c6", name: "Hooli Inc", revenue: 320000, churnRisk: 0.22, segment: "Enterprise", industry: "Tech", joinedDate: "2023-06-14", lastActive: "2026-06-14" },
  { id: "c7", name: "Soylent Green Co", revenue: 95000, churnRisk: 0.78, segment: "Mid-Market", industry: "Retail", joinedDate: "2024-02-18", lastActive: "2026-05-12" },
  { id: "c8", name: "Cyberdyne Systems", revenue: 180000, churnRisk: 0.10, segment: "Enterprise", industry: "Finance", joinedDate: "2023-10-05", lastActive: "2026-06-12" },
  { id: "c9", name: "Wayne Enterprises", revenue: 400000, churnRisk: 0.02, segment: "Enterprise", industry: "Healthcare", joinedDate: "2022-04-12", lastActive: "2026-06-16" },
  { id: "c10", name: "Stark Industries", revenue: 380000, churnRisk: 0.18, segment: "Enterprise", industry: "Tech", joinedDate: "2022-09-30", lastActive: "2026-06-15" },
  { id: "c11", name: "Pied Piper", revenue: 12000, churnRisk: 0.90, segment: "SMB", industry: "Tech", joinedDate: "2025-08-20", lastActive: "2026-06-02" },
  { id: "c12", name: "Aperture Science", revenue: 65000, churnRisk: 0.35, segment: "Mid-Market", industry: "Education", joinedDate: "2024-07-19", lastActive: "2026-06-11" },
  { id: "c13", name: "Dunder Mifflin", revenue: 28000, churnRisk: 0.52, segment: "SMB", industry: "Retail", joinedDate: "2024-10-05", lastActive: "2026-06-05" },
  { id: "c14", name: "Massive Dynamic", revenue: 210000, churnRisk: 0.28, segment: "Enterprise", industry: "Healthcare", joinedDate: "2023-12-01", lastActive: "2026-06-14" },
  { id: "c15", name: "Tyrell Corp", revenue: 135000, churnRisk: 0.40, segment: "Mid-Market", industry: "Tech", joinedDate: "2024-05-14", lastActive: "2026-06-08" }
];

// Helper to determine churn risk group
const getRiskCategory = (risk) => {
  if (risk < 0.3) return 'Low';
  if (risk < 0.7) return 'Medium';
  return 'High';
};

// Health Check
app.get('/api/health', (req, res) => {
  res.json({ status: 'healthy', timestamp: new Date(), clientCount: clients.length });
});

// GET /api/clients - List all clients with optional query filters
app.get('/api/clients', (req, res) => {
  let filteredClients = [...clients];
  const { segment, riskCategory, industry } = req.query;

  if (segment) {
    filteredClients = filteredClients.filter(c => c.segment.toLowerCase() === segment.toLowerCase());
  }

  if (riskCategory) {
    filteredClients = filteredClients.filter(c => getRiskCategory(c.churnRisk).toLowerCase() === riskCategory.toLowerCase());
  }

  if (industry) {
    filteredClients = filteredClients.filter(c => c.industry.toLowerCase() === industry.toLowerCase());
  }

  res.json(filteredClients);
});

// POST /api/clients - Ingest client records
app.post('/api/clients', (req, res) => {
  const data = req.body;
  
  if (!data) {
    return res.status(400).json({ error: 'No data provided' });
  }

  const newRecords = Array.isArray(data) ? data : [data];
  const ingested = [];

  for (const record of newRecords) {
    if (!record.name || record.revenue === undefined || record.churnRisk === undefined) {
      return res.status(400).json({ error: 'Invalid client record structure. Name, revenue, and churnRisk are required.' });
    }

    const newClient = {
      id: record.id || `c_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
      name: record.name,
      revenue: parseFloat(record.revenue),
      churnRisk: parseFloat(record.churnRisk),
      segment: record.segment || 'SMB',
      industry: record.industry || 'Other',
      joinedDate: record.joinedDate || new Date().toISOString().split('T')[0],
      lastActive: record.lastActive || new Date().toISOString().split('T')[0]
    };

    clients.push(newClient);
    ingested.push(newClient);
  }

  res.status(201).json({
    message: `Successfully ingested ${ingested.length} client record(s)`,
    records: ingested
  });
});

// GET /api/analysis - Returns aggregated analysis results
app.get('/api/analysis', (req, res) => {
  if (clients.length === 0) {
    return res.json({
      totalRevenue: 0,
      averageRevenue: 0,
      clientCount: 0,
      averageChurnRisk: 0,
      riskDistribution: { Low: 0, Medium: 0, High: 0 },
      segmentSummary: {},
      industrySummary: {}
    });
  }

  const totalRevenue = clients.reduce((sum, c) => sum + c.revenue, 0);
  const totalChurnRisk = clients.reduce((sum, c) => sum + c.churnRisk, 0);
  const averageRevenue = totalRevenue / clients.length;
  const averageChurnRisk = totalChurnRisk / clients.length;

  // Churn risk distribution
  const riskDistribution = { Low: 0, Medium: 0, High: 0 };
  clients.forEach(c => {
    const cat = getRiskCategory(c.churnRisk);
    riskDistribution[cat]++;
  });

  // Segment Summary
  const segments = {};
  clients.forEach(c => {
    if (!segments[c.segment]) {
      segments[c.segment] = { count: 0, totalRevenue: 0, totalChurnRisk: 0 };
    }
    segments[c.segment].count++;
    segments[c.segment].totalRevenue += c.revenue;
    segments[c.segment].totalChurnRisk += c.churnRisk;
  });

  const segmentSummary = {};
  Object.keys(segments).forEach(seg => {
    segmentSummary[seg] = {
      clientCount: segments[seg].count,
      totalRevenue: segments[seg].totalRevenue,
      averageRevenue: segments[seg].totalRevenue / segments[seg].count,
      averageChurnRisk: segments[seg].totalChurnRisk / segments[seg].count
    };
  });

  // Industry Summary
  const industries = {};
  clients.forEach(c => {
    if (!industries[c.industry]) {
      industries[c.industry] = { count: 0, totalRevenue: 0, totalChurnRisk: 0 };
    }
    industries[c.industry].count++;
    industries[c.industry].totalRevenue += c.revenue;
    industries[c.industry].totalChurnRisk += c.churnRisk;
  });

  const industrySummary = {};
  Object.keys(industries).forEach(ind => {
    industrySummary[ind] = {
      clientCount: industries[ind].count,
      totalRevenue: industries[ind].totalRevenue,
      averageRevenue: industries[ind].totalRevenue / industries[ind].count,
      averageChurnRisk: industries[ind].totalChurnRisk / industries[ind].count
    };
  });

  res.json({
    clientCount: clients.length,
    totalRevenue,
    averageRevenue,
    averageChurnRisk,
    riskDistribution,
    segmentSummary,
    industrySummary
  });
});

app.listen(PORT, () => {
  console.log(`Server is running on port ${PORT}`);
});
