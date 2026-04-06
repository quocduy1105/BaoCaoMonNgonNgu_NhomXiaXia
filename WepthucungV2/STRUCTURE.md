# Project Structure - WepthucungV2 (Structure 4 Pattern)

## Architecture Pattern: MVC (Model-View-Controller) - S4

This project follows a **MVC architecture** with Structure 4 pattern for backend organization, featuring separation of concerns across frontend and backend with flattened directory structure.

---

## Backend Structure (ume-backend) - Structure 4 Pattern

```
ume-backend/
├── bin/                           # Application entry points
│   └── www                        # Server startup script
├── controllers/                   # Business Logic Layer
│   ├── admin.controller.js
│   ├── ai.controller.js
│   ├── appointment.controller.js
│   ├── auth.controller.js
│   ├── brand.controller.js
│   ├── category.controller.js
│   ├── chat.controller.js
│   ├── contact.controller.js
│   ├── notification.controller.js
│   ├── order.controller.js
│   ├── pet.controller.js
│   ├── product.controller.js
│   ├── promotion.controller.js
│   ├── review.controller.js
│   ├── service.controller.js
│   ├── settings.controller.js
│   ├── staff.controller.js
│   └── user.controller.js
├── routes/                        # API Endpoints
│   ├── admin.routes.js
│   ├── ai.routes.js
│   ├── appointment.routes.js
│   ├── auth.routes.js
│   ├── brand.routes.js
│   ├── category.routes.js
│   ├── chat.routes.js
│   ├── contact.routes.js
│   ├── notification.routes.js
│   ├── order.routes.js
│   ├── pet.routes.js
│   ├── product.routes.js
│   ├── promotion.routes.js
│   ├── review.routes.js
│   ├── service.routes.js
│   ├── settings.routes.js
│   ├── staff.routes.js
│   ├── upload.routes.js
│   └── user.routes.js
├── schemas/                       # Database Models/Schemas
│   ├── Appointment.js
│   ├── Brand.js
│   ├── Category.js
│   ├── ChatMessage.js
│   ├── Contact.js
│   ├── Notification.js
│   ├── Order.js
│   ├── Pet.js
│   ├── Product.js
│   ├── Promotion.js
│   ├── Review.js
│   ├── Service.js
│   ├── ServiceCategory.js
│   ├── Settings.js
│   ├── Staff.js
│   └── User.js
├── utils/                         # Utility Functions & Helpers
│   ├── auth.js                   # Authentication utilities
│   ├── upload.js                 # File upload utilities
│   ├── validate.js               # Validation utilities
│   └── [other utils]
├── resources/                     # Static Resources & Constants
│   └── [resource files]
├── uploads/                       # File Storage
│   ├── categories/
│   ├── general/
│   ├── pets/
│   ├── products/
│   └── staff/
├── middleware/                    # Middleware Handlers (optional)
│   ├── auth.js
│   ├── upload.js
│   └── validate.js
├── sockets/                       # WebSocket Handlers
│   └── [socket files]
├── models/                        # ML Models
│   └── yolo26n.onnx
├── app.js                         # Main application file
├── seed.js                        # Database seeding
├── package.json
└── package-lock.json
```

### Backend Layers

| Layer | Purpose | Location |
|-------|---------|----------|
| **Schemas** | Database schemas & ORM definitions | `schemas/` |
| **Controllers** | Request handlers & business logic | `controllers/` |
| **Routes** | API endpoint definitions | `routes/` |
| **Utilities** | Request interceptors (auth, validation, upload) | `utils/` |
| **Resources** | Static resources & constants | `resources/` |
| **Sockets** | Real-time communication handlers | `sockets/` |
| **Bin** | Application entry points | `bin/` |

---

## Frontend Structure (ume-react)

```
ume-react/
├── src/
│   ├── App.tsx                   # Root component
│   ├── main.tsx                  # Application entry point
│   ├── config.ts                 # Application configuration
│   ├── components/               # Reusable UI components
│   ├── pages/                    # Page-level components
│   ├── services/                 # API integration layer
│   │   └── api.ts               # API client
│   ├── contexts/                 # React Context (State Management)
│   ├── guards/                   # Route guards & authentication
│   ├── models/                   # TypeScript interfaces/types
│   ├── data/                     # Static data & constants
│   └── styles/                   # Global styles
├── public/
│   └── assets/                   # Static assets
├── index.html                    # HTML entry point
├── package.json
├── tsconfig.json                 # TypeScript configuration
├── tsconfig.app.json
├── tsconfig.node.json
├── vite.config.ts                # Vite configuration
└── eslint.config.js              # ESLint configuration
```

### Frontend Architecture

| Layer | Purpose | Location |
|-------|---------|----------|
| **Components** | Reusable UI building blocks | `src/components/` |
| **Pages** | Full page components/views | `src/pages/` |
| **Services** | API client & HTTP requests | `src/services/` |
| **State Management** | React Context for global state | `src/contexts/` |
| **Type Definitions** | TypeScript interfaces & types | `src/models/` |
| **Guards** | Route protection & authorization | `src/guards/` |
| **Data** | Constants & static data | `src/data/` |

---

## Root Level Files

```
.
├── BAO_CAO_CONG_CU_PHAT_TRIEN_PHAN_MEM.md    # Project documentation
├── create_word_report.py                      # Report generation script
├── setup-WepthucungV2.ps1                     # Windows setup script
├── yolo26n.onnx                               # AI model file
├── yolo26n.pt                                 # AI model file (PyTorch)
├── WepthucungV2/                              # Main project folder
│   ├── docs/                                  # Project documentation
│   ├── deploy.sh                              # Deployment script
│   ├── setup-vps.sh                           # VPS setup script
│   ├── nginx-temp.conf                        # Nginx configuration
│   ├── ecosystem.config.js                    # PM2 ecosystem file
│   ├── ume-backend/                           # Backend API
│   └── ume-react/                             # Frontend UI
└── README.md                                  # Repository README
```

---

## Data Flow

```
┌─────────────────────────────────────────────┐
│           FRONTEND (React)                  │
│  ┌──────────────────────────────────────┐   │
│  │ UI Components (components/)           │   │
│  │         ↓                             │   │
│  │ Page Components (pages/)              │   │
│  │         ↓                             │   │
│  │ Contexts/State (contexts/)            │   │
│  │         ↓                             │   │
│  │ API Services (services/api.ts)        │   │
│  └──────────────────────────────────────┘   │
└──────────────────┬──────────────────────────┘
                   │ HTTP/WebSocket
┌──────────────────┴──────────────────────────┐
│      BACKEND (Node.js/Express) - S4         │
│  ┌──────────────────────────────────────┐   │
│  │ Routes (routes/)                     │   │
│  │    ↓                                 │   │
│  │ Utilities (utils/)                   │   │
│  │    ↓                                 │   │
│  │ Controllers (controllers/)           │   │
│  │    ↓                                 │   │
│  │ WebSockets + Resources               │   │
│  │    ↓                                 │   │
│  │ Schemas (schemas/)                   │   │
│  │    ↓                                 │   │
│  │ Database                             │   │
│  └──────────────────────────────────────┘   │
└─────────────────────────────────────────────┘
```

---

## Key Features by Module

| Module | Functionality |
|--------|---------------|
| **Admin** | Dashboard, system management, user administration |
| **Auth** | User authentication, JWT tokens, login/register |
| **User** | User profile, account management |
| **Product** | Product catalog, inventory management |
| **Order** | Order management, payment processing |
| **Appointment** | Service appointment booking, scheduling |
| **Service** | Pet services catalog, service management |
| **Pet** | Pet profile management, medical records |
| **Review** | Customer reviews and ratings |
| **Chat** | Real-time messaging system |
| **Notification** | System notifications and alerts |
| **AI** | AI-powered pet detection and classification |
| **Brand** | Brand management |
| **Category** | Product/service categorization |
| **Promotion** | Discount codes and promotions |

---

## Technology Stack

### Backend
- **Runtime**: Node.js
- **Framework**: Express.js
- **Database**: MongoDB (via Mongoose)
- **Real-time**: Socket.io
- **File Upload**: Multer
- **Authentication**: JWT

### Frontend
- **Framework**: React
- **Language**: TypeScript
- **Build Tool**: Vite
- **State Management**: React Context API
- **Styling**: CSS (with styles/ folder)
- **Linting**: ESLint

### Deployment
- **Server**: Nginx
- **Process Manager**: PM2 (ecosystem.config.js)
- **Deployment**: Shell scripts (deploy.sh, setup-vps.sh)

---

## Configuration Files

| File | Purpose |
|------|---------|
| `package.json` | Node.js dependencies & scripts |
| `tsconfig.json` | TypeScript configuration (Frontend) |
| `vite.config.ts` | Vite bundler configuration |
| `eslint.config.js` | Code linting rules |
| `ecosystem.config.js` | PM2 process management |
| `nginx-temp.conf` | Web server configuration |
| `.gitignore` | Git ignore rules |

---

## Notes

- **Structure 4 Pattern**: Flattened directory structure for easier navigation and scalability
- **Separation of Concerns**: Each layer has distinct responsibilities
- **Utility-Based**: Middleware functionality organized in `utils/` folder
- **Schema-Driven**: Database models organized as schemas rather than models folder
- **Scalability**: Resource layer allows for shared static data and constants
- **Type Safety**: Frontend uses TypeScript for better development experience
- **Real-time Communication**: WebSocket support for live features
- **File Management**: Organized upload directory structure for different content types
- **ML Integration**: YOLO model support for AI features
