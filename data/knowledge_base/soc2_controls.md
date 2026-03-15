# SOC2 Trust Service Criteria

## Common Criteria (CC Series)

### CC6.1 - Logical and Physical Access Controls
The entity implements logical access security software, infrastructure, and architectures over protected information assets.
- Identifies and manages the inventory of information assets
- Restricts logical access to information assets
- Considers network segmentation
- Manages points of access
- Restricts access to information assets based on authorizations
- Manages identification credentials

### CC6.2 - User Authentication
Prior to issuing system credentials and granting system access, the entity registers and authorizes new internal and external users.
- Controls access credentials to protected assets
- Removes access to protected assets when appropriate
- Reviews appropriateness of access credentials

### CC6.3 - Role-Based Access
The entity authorizes, modifies, or removes access to data, software, functions, and other protected information assets based on roles.
- Creates or modifies access to protected information assets
- Removes access when no longer required
- Uses role-based access controls

### CC6.6 - System Boundaries
The entity implements logical access security measures to protect against threats from sources outside its system boundaries.
- Restricts access through system boundaries
- Implements boundary protection systems (firewalls, DMZs)
- Requires authentication before access
- Monitors and reviews external connections

### CC7.1 - System Monitoring
To meet its objectives, the entity uses detection and monitoring procedures to identify changes to configurations that result in the introduction of new vulnerabilities.
- Uses defined configuration standards
- Monitors infrastructure and software for noncompliance
- Implements change-detection mechanisms
- Detects unknown or unauthorized components

### CC7.2 - Anomaly Detection
The entity monitors system components and the operation of those components for anomalies.
- Implements detection policies
- Designs detection measures for timely discovery
- Monitors for anomalies that indicate actual/potential misuse
- Responds to anomalies by investigating and taking corrective action

### CC8.1 - Change Management
The entity authorizes, designs, develops, configures, documents, tests, approves, and implements changes.
- Manages changes throughout the lifecycle
- Authorizes changes before implementation
- Designs and develops changes in a controlled manner
- Documents changes to support ongoing maintenance
- Tests changes in a controlled environment
- Approves changes before migration to production

### CC9.1 - Risk Mitigation
The entity identifies, selects, and develops risk mitigation activities.
- Considers mitigation techniques
- Assesses residual risk
- Monitors risk mitigation effectiveness
