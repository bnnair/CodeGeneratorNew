from itertools import batched
reviewList = [
    {
      "review_type": "UI/UX Design - Frontend",
      "review_content": "The backlog lacks comprehensive user journey mapping for critical trading workflows. Specifically missing detailed step-by-step user flows for complex order placement (bracket orders, OCO orders) with decision points and error handling paths. The current stories (US-UI-043) touch on this but lack specific flow diagrams and detailed interaction patterns for trading-specific operations.",
      "action_required": "Add story US-UI-043-01: 'Detailed User Journey Mapping for Complex Order Workflows' with acceptance criteria including step-by-step flow diagrams for bracket orders, OCO orders, and GTT orders with decision points, error handling paths, and user guidance patterns."
    },
    {
      "review_type": "Component Architecture - Frontend",
      "review_content": "Missing comprehensive component lifecycle management patterns for trading operations. Current stories (US-UI-004K) address general lifecycle but lack specific patterns for trading components dealing with WebSocket connections, real-time data binding, and cleanup during complex trading operations. Need specific patterns for component initialization, real-time data subscription, and proper cleanup to prevent memory leaks.",
      "action_required": "Add story US-UI-004K-01: 'Trading Component Lifecycle Management Patterns' with acceptance criteria covering initialization patterns for trading data subscription, real-time data binding lifecycle with cleanup, and component lifecycle testing with various trading scenarios."
    },
    {
      "review_type": "Technical Implementation - Frontend",
      "review_content": "Missing comprehensive browser compatibility requirements and testing strategies. Current backlog lacks specific supported browser versions, polyfill strategies, and cross-browser testing approaches. Story US-UI-044 addresses this but needs specific browser versions (Chrome 90+, Firefox 88+, Safari 14+, Edge 90+) and testing strategies for trading-specific features across different browsers.",
      "action_required": "Enhance story US-UI-044 with specific browser compatibility requirements including supported versions, polyfill strategies for missing features, and cross-browser testing automation with BrowserStack or Sauce Labs integration."
    },
    {
      "review_type": "API Design - Backend",
      "review_content": "Missing comprehensive REST API endpoint specifications for all trading operations. Current stories (US-API-022) address this but lack complete endpoint catalogs with exact URLs, HTTP methods, and comprehensive OpenAPI 3.0 specifications. Need specific endpoints for all trading operations including strategy management, order execution, portfolio data, and risk calculations.",
      "action_required": "Add story US-API-022-01: 'Complete REST API Endpoint Catalog' with acceptance criteria including complete endpoint catalog with exact URLs, HTTP methods, request/response schemas using OpenAPI 3.0, and comprehensive API documentation with testing capabilities."
    },
    {
      "review_type": "API Design - Backend",
      "review_content": "Missing Protocol Buffers message schema implementation for real-time streaming data. Current stories (US-API-020) address this but lack specific message format definitions for different trading data types. Need comprehensive Protocol Buffers schema definitions for market data (tick, depth, OHLC), order events, and portfolio updates to optimize bandwidth usage.",
      "action_required": "Enhance story US-API-020 with specific Protocol Buffers schema definitions for all trading data types, message format examples, serialization/deserialization performance benchmarks, and code generation for multiple languages."
    },
    {
      "review_type": "Database Architecture - Backend",
      "review_content": "Missing comprehensive database schema documentation with complete ER diagrams. Current stories (US-DB-014) address schema documentation but lack detailed entity-relationship diagrams for all major entities with clear relationship definitions. Need complete ER diagrams showing relationships between User-Strategy-Order-Position with cardinality, foreign key constraints, and cascade rules.",
      "action_required": "Add story US-DB-014-01: 'Complete Database ER Diagrams and Relationship Documentation' with acceptance criteria including detailed ER diagrams for all entities, relationship definitions with cardinality, foreign key constraints documentation, and join strategies for complex queries."
    },
    {
      "review_type": "Database Architecture - Backend",
      "review_content": "Missing comprehensive query optimization strategy for trading operations. Current stories (US-DB-015) address query optimization but lack specific indexing approaches for different trading queries. Need comprehensive indexing strategy for orders (by user and status), positions (by user and instrument), strategies (by user and state), and market data queries.",
      "action_required": "Enhance story US-DB-015 with specific indexing strategies for all trading queries, query execution plan analysis, materialized view strategies for complex aggregations, and query performance monitoring with specific latency targets."
    },
    {
      "review_type": "System Architecture - Backend",
      "review_content": "Missing comprehensive service architecture documentation with clear service boundaries. Current stories (US-ARCH-012) address service architecture but lack complete architecture diagrams showing all services and their relationships. Need detailed service responsibility matrix, API contracts for all services, and service dependency mapping with circular dependency prevention.",
      "action_required": "Add story US-ARCH-012-01: 'Complete Service Architecture Documentation' with acceptance criteria including complete service architecture diagrams, service responsibility matrix with ownership definitions, API contracts for all services, and service dependency mapping."
    },
    {
      "review_type": "System Architecture - Backend",
      "review_content": "Missing comprehensive microservices integration patterns for trading operations. Current stories (US-ARCH-013) address integration patterns but lack specific protocol choices (REST, gRPC, message queues) and communication patterns for different trading scenarios. Need inter-service communication patterns, service discovery implementation, and load balancing strategies.",
      "action_required": "Enhance story US-ARCH-013 with specific inter-service communication patterns, protocol choices for different scenarios, service discovery and registration details, load balancing strategies, and distributed transaction patterns with saga implementation."
    },
    {
      "review_type": "State Management - Frontend",
      "review_content": "Missing comprehensive state management for complex order workflows. Current stories (US-UI-010G) address complex order workflow state management but lack specific state management patterns for bracket orders, OCO orders, and GTT orders with parent-child relationships. Need state tracking for multi-step orders, order relationship management, and state synchronization with broker API.",
      "action_required": "Add story US-UI-010G-01: 'Complex Order Workflow State Management Implementation' with acceptance criteria covering bracket order parent-child tracking, OCO order automatic cancellation logic, GTT order trigger handling, and state synchronization patterns."
    },
    {
      "review_type": "Real-time Data Architecture - Backend",
      "review_content": "Missing comprehensive real-time data consistency testing strategy. Current stories (US-INTEG-009) address data consistency testing but lack specific testing approaches for high-frequency scenarios and network partitions. Need testing approaches for validating data consistency across services during normal operations, network partition simulation, and recovery scenario testing.",
      "action_required": "Enhance story US-INTEG-009 with specific testing approaches for data consistency validation, network partition simulation with automated recovery, cross-service data validation tools, and consistency testing under various market conditions."
    },
    {
      "review_type": "Real-time Data Architecture - Frontend",
      "review_content": "Missing comprehensive WebSocket data processing optimization for high-frequency scenarios. Current stories (US-UI-011C) address high-frequency data processing but lack specific optimization strategies for 100+ messages per second scenarios. Need message batching strategies, selective component re-rendering, update throttling during market volatility, and memory-efficient data structures.",
      "action_required": "Add story US-UI-011C-01: 'High-Frequency WebSocket Data Processing Implementation' with acceptance criteria covering message batching for high-frequency streams, selective re-rendering based on data priority, update throttling during volatility spikes, and performance benchmarks for 100+ messages/second scenarios."
    },
    {
      "review_type": "Charting & Visualization - Frontend",
      "review_content": "Missing comprehensive charting library technology selection and integration strategy. Current stories (US-CHART-001) address charting library evaluation but lack specific technology recommendation and integration patterns. Need comprehensive evaluation of charting options (TradingView widget, Chart.js, D3.js), technology recommendation based on trading requirements, and integration patterns with real-time data streams.",
      "action_required": "Enhance story US-CHART-001 with specific charting library evaluation criteria, technology recommendation with justification, integration patterns with platform's real-time data streams, and performance benchmarks for different charting technologies."
    },
    {
      "review_type": "Performance Optimization - Frontend",
      "review_content": "Missing comprehensive frontend performance optimization with specific latency targets. Current stories (US-PERF-007) address frontend performance but lack specific performance targets for different trading operations. Need specific latency targets: order placement response <500ms, chart updates <100ms, WebSocket processing <50ms, with performance monitoring and regression detection.",
      "action_required": "Add story US-PERF-007-01: 'Frontend Performance Implementation with Latency Targets' with acceptance criteria covering specific performance targets for all trading operations, component rendering optimization, virtual scrolling implementation, and performance monitoring with real-time metrics."
    },
    {
      "review_type": "Performance Optimization - Backend",
      "review_content": "Missing comprehensive trading query performance optimization with specific indexing strategies. Current stories (US-PERF-006) address query optimization but lack specific composite indexing strategies for different trading queries. Need composite indexing for orders (user and status), positions (user and instrument), strategies (user and state), with query execution plan analysis and materialized view strategies.",
      "action_required": "Enhance story US-PERF-006 with specific composite indexing strategies for all trading queries, query execution plan analysis, materialized view strategies for rolling P&L calculations, and query performance monitoring with latency targets."
    },
    {
      "review_type": "Data Consistency - Backend",
      "review_content": "Missing comprehensive trading data consistency patterns with reconciliation procedures. Current stories (US-CONSIST-001) address consistency patterns but lack specific reconciliation procedures for trading data. Need eventual consistency patterns for non-critical data, real-time consistency validation for critical trading data (orders, positions), and automated reconciliation procedures with performance optimization.",
      "action_required": "Add story US-CONSIST-001-01: 'Trading Data Consistency Implementation' with acceptance criteria covering eventual consistency patterns, real-time consistency validation for critical data, automated reconciliation procedures, and consistency monitoring with automated alerts."
    }
  ]

review_list = []


review1 = {
  "review_type": "UI/UX Design - Frontend",
  "review_content": "update done",
  "action_required": "coompletely done"
}
reviewList[0] = review1
print(reviewList)
