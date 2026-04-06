# -*- coding: utf-8 -*-
from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml
import os

doc = Document()

# Figure counter
figure_counter = [0]
figure_list = []

# ═══════════════════════════════════════
# STYLES
# ═══════════════════════════════════════
style = doc.styles['Normal']
font = style.font
font.name = 'Times New Roman'
font.size = Pt(13)
style.paragraph_format.line_spacing = 1.5
style.paragraph_format.space_after = Pt(6)

# Set default font for East Asian
rFonts = style.element.rPr.rFonts if style.element.rPr is not None else None
if rFonts is None:
    rPr = style.element.get_or_add_rPr()
    rFonts = parse_xml(f'<w:rFonts {nsdecls("w")} w:eastAsia="Times New Roman"/>')
    rPr.append(rFonts)

for i in range(1, 4):
    h_style = doc.styles[f'Heading {i}']
    h_style.font.name = 'Times New Roman'
    h_style.font.color.rgb = RGBColor(0, 0, 0)
    h_style.font.bold = True
    if i == 1:
        h_style.font.size = Pt(16)
    elif i == 2:
        h_style.font.size = Pt(14)
    else:
        h_style.font.size = Pt(13)

# ═══════════════════════════════════════
# HELPER FUNCTIONS
# ═══════════════════════════════════════
def add_paragraph(text, bold=False, italic=False, size=None, align=None, space_before=0, space_after=6):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = 'Times New Roman'
    run.bold = bold
    run.italic = italic
    if size:
        run.font.size = Pt(size)
    if align == 'center':
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align == 'right':
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    return p

def add_bullet(text, level=0):
    p = doc.add_paragraph(style='List Bullet')
    p.clear()
    run = p.add_run(text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(13)
    if level > 0:
        p.paragraph_format.left_indent = Cm(1.5 * level)
    return p

def add_table(headers, rows, col_widths=None):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    # Header
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ''
        p = cell.paragraphs[0]
        run = p.add_run(h)
        run.bold = True
        run.font.name = 'Times New Roman'
        run.font.size = Pt(12)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="4472C4"/>')
        cell._tc.get_or_add_tcPr().append(shading)
        run.font.color.rgb = RGBColor(255, 255, 255)
    # Rows
    for r_idx, row in enumerate(rows):
        for c_idx, val in enumerate(row):
            cell = table.rows[r_idx + 1].cells[c_idx]
            cell.text = ''
            p = cell.paragraphs[0]
            run = p.add_run(str(val))
            run.font.name = 'Times New Roman'
            run.font.size = Pt(11)
            if r_idx % 2 == 1:
                shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="D9E2F3"/>')
                cell._tc.get_or_add_tcPr().append(shading)
    if col_widths:
        for i, w in enumerate(col_widths):
            for row in table.rows:
                row.cells[i].width = Cm(w)
    doc.add_paragraph()
    return table

def add_page_break():
    doc.add_page_break()

def heading1(text):
    h = doc.add_heading(text, level=1)
    for run in h.runs:
        run.font.name = 'Times New Roman'
        run.font.color.rgb = RGBColor(0, 51, 102)
    return h

def heading2(text):
    h = doc.add_heading(text, level=2)
    for run in h.runs:
        run.font.name = 'Times New Roman'
        run.font.color.rgb = RGBColor(0, 51, 102)
    return h

def heading3(text):
    h = doc.add_heading(text, level=3)
    for run in h.runs:
        run.font.name = 'Times New Roman'
    return h

def add_page_number(doc_obj):
    """Add page number to footer of all sections"""
    for section in doc_obj.sections:
        footer = section.footer
        footer.is_linked_to_previous = False
        p = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        # Page number field
        run = p.add_run()
        run.font.name = 'Times New Roman'
        run.font.size = Pt(10)
        fldChar1 = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="begin"/>')
        run._r.append(fldChar1)
        run2 = p.add_run()
        instrText = parse_xml(f'<w:instrText {nsdecls("w")} xml:space="preserve"> PAGE </w:instrText>')
        run2._r.append(instrText)
        run3 = p.add_run()
        fldChar2 = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="separate"/>')
        run3._r.append(fldChar2)
        run4 = p.add_run('1')
        run4.font.name = 'Times New Roman'
        run4.font.size = Pt(10)
        run5 = p.add_run()
        fldChar3 = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="end"/>')
        run5._r.append(fldChar3)

def add_figure_placeholder(caption):
    """Add a figure placeholder with auto-numbered caption"""
    figure_counter[0] += 1
    fig_num = figure_counter[0]
    figure_list.append(f'Hình {fig_num}: {caption}')
    
    # Placeholder box
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(f'[Chèn hình ảnh: {caption}]')
    run.font.name = 'Times New Roman'
    run.font.size = Pt(11)
    run.italic = True
    run.font.color.rgb = RGBColor(255, 0, 0)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    pPr = p._element.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>' 
        f'  <w:top w:val="single" w:sz="4" w:space="8" w:color="FF0000"/>'
        f'  <w:left w:val="single" w:sz="4" w:space="8" w:color="FF0000"/>'
        f'  <w:bottom w:val="single" w:sz="4" w:space="8" w:color="FF0000"/>'
        f'  <w:right w:val="single" w:sz="4" w:space="8" w:color="FF0000"/>'
        f'</w:pBdr>'
    )
    pPr.append(pBdr)
    
    # Caption below
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_cap = cap.add_run(f'Hình {fig_num}: {caption}')
    run_cap.font.name = 'Times New Roman'
    run_cap.font.size = Pt(11)
    run_cap.italic = True
    cap.paragraph_format.space_after = Pt(12)
    return fig_num

def add_screenshot_placeholder(caption):
    """Legacy - now calls add_figure_placeholder"""
    return add_figure_placeholder(caption)

# ═══════════════════════════════════════
# TRANG BÌA
# ═══════════════════════════════════════
for _ in range(4):
    doc.add_paragraph()

add_paragraph('TRƯỜNG ĐẠI HỌC [TÊN TRƯỜNG]', bold=True, size=16, align='center')
add_paragraph('KHOA CÔNG NGHỆ THÔNG TIN', bold=True, size=14, align='center')

doc.add_paragraph()
doc.add_paragraph()

add_paragraph('BÁO CÁO MÔN HỌC', bold=True, size=20, align='center')
add_paragraph('CÔNG CỤ PHÁT TRIỂN PHẦN MỀM', bold=True, size=18, align='center')

doc.add_paragraph()

add_paragraph('Đề tài:', bold=True, size=14, align='center')
add_paragraph('HỆ THỐNG QUẢN LÝ DỊCH VỤ THÚ CƯNG', bold=True, size=16, align='center')
add_paragraph('UME PET SALON', bold=True, size=16, align='center')

doc.add_paragraph()
doc.add_paragraph()

add_paragraph('Giảng viên hướng dẫn: [Tên GVHD]', size=13, align='center')

doc.add_paragraph()

add_paragraph('Nhóm sinh viên thực hiện:', bold=True, size=13, align='center')
add_table(
    ['STT', 'Họ và Tên', 'MSSV', 'Vai trò'],
    [
        ['1', 'Phạm Minh Vĩ', '228060365', 'Nhóm trưởng (Leader)'],
        ['2', 'Vũ Ngọc Hải', '2280618852', 'Backend Developer'],
        ['3', 'Trương Quốc Duy', '2280600499', 'Frontend Developer'],
        ['4', 'Nguyễn Cao Minh Trịnh', '2280603399', 'Frontend Developer'],
        ['5', 'Trần Thanh Thúy', '2280603140', 'Tester/QA'],
    ],
    col_widths=[1.5, 5, 3.5, 5]
)

add_paragraph('Năm học: 2025 - 2026', bold=True, size=13, align='center')

add_page_break()

# ═══════════════════════════════════════
# MỤC LỤC
# ═══════════════════════════════════════
add_paragraph('MỤC LỤC', bold=True, size=16, align='center', space_after=12)

toc_items = [
    ('Chương 1: Giới thiệu đề tài', 1),
    ('1.1. Mô tả dự án', 2),
    ('1.2. Công nghệ sử dụng', 2),
    ('1.3. Kiến trúc hệ thống', 2),
    ('1.4. Cấu trúc thư mục dự án', 2),
    ('Chương 2: Công cụ phát triển phần mềm sử dụng', 1),
    ('2.1. Visual Studio Code', 2),
    ('2.2. Git & GitHub', 2),
    ('2.3. Jira (Atlassian)', 2),
    ('2.4. MongoDB Compass', 2),
    ('2.5. Postman / Thunder Client', 2),
    ('2.6. Node.js & npm', 2),
    ('2.7. Công cụ AI', 2),
    ('2.8. Deployment Tools', 2),
    ('Chương 3: Quy trình làm việc nhóm (Scrum)', 1),
    ('3.1. Phương pháp Agile/Scrum', 2),
    ('3.2. Vai trò trong nhóm', 2),
    ('3.3. Quy trình làm việc của 1 Task', 2),
    ('3.4. Commit Convention', 2),
    ('3.5. Branching Strategy (Git Flow)', 2),
    ('Chương 4: Quản lý mã nguồn với Git & GitHub', 1),
    ('4.1. Thống kê Git Repository', 2),
    ('4.2. Thống kê commits theo thành viên', 2),
    ('4.3. Danh sách Branches', 2),
    ('4.4. Tags & Milestones', 2),
    ('4.5. Lịch sử commits chi tiết', 2),
    ('Chương 5: Phân công công việc & Tiến độ theo Sprint', 1),
    ('5.1. Tổng quan phân công', 2),
    ('5.2. Biểu đồ Timeline dự án', 2),
    ('Chương 6: Kiểm thử phần mềm', 1),
    ('6.1. Kế hoạch kiểm thử', 2),
    ('6.2. Tổng hợp kết quả theo Sprint', 2),
    ('6.3. Kết quả kiểm thử cuối cùng', 2),
    ('6.4. Kiểm thử hiệu năng', 2),
    ('6.5. Kiểm thử bảo mật', 2),
    ('6.6. Kiểm thử trình duyệt', 2),
    ('Chương 7: Triển khai & Vận hành', 1),
    ('Chương 8: Kết luận', 1),
    ('Phụ lục', 1),
]
for item, level in toc_items:
    p = doc.add_paragraph()
    run = p.add_run(item)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(13)
    if level == 1:
        run.bold = True
    p.paragraph_format.left_indent = Cm(1.0 * (level - 1))
    p.paragraph_format.space_after = Pt(2)

add_page_break()

# ═══════════════════════════════════════
# DANH MỤC HÌNH ẢNH (placeholder - sẽ điền sau khi tất cả hình được thêm)
# ═══════════════════════════════════════
# We'll insert the figure list page at the end, after we know all figures
figure_list_insert_index = len(doc.element.body)

add_page_break()

# ═══════════════════════════════════════
# CHƯƠNG 1: GIỚI THIỆU ĐỀ TÀI
# ═══════════════════════════════════════
heading1('CHƯƠNG 1: GIỚI THIỆU ĐỀ TÀI')

heading2('1.1. Mô tả dự án')
add_paragraph('UME Pet Salon là hệ thống quản lý dịch vụ thú cưng toàn diện, được phát triển nhằm cung cấp giải pháp số hóa cho các cửa hàng thú cưng. Hệ thống bao gồm các chức năng chính:')
add_bullet('Quản lý sản phẩm thú cưng: Thức ăn, đồ chơi, phụ kiện với phân loại theo danh mục và thương hiệu')
add_bullet('Đặt lịch dịch vụ grooming/spa: Chọn dịch vụ, nhân viên, ngày giờ phù hợp')
add_bullet('Marketplace thú cưng: Đăng bán/nhận nuôi/tìm thú cưng thất lạc')
add_bullet('AI nhận diện giống thú cưng: Upload ảnh → nhận diện loài và giống (120+ giống)')
add_bullet('AI Chatbot tư vấn: Tư vấn chăm sóc thú cưng thông minh')
add_bullet('Quản trị hệ thống: Dashboard, báo cáo doanh thu, quản lý toàn bộ nghiệp vụ')

heading2('1.2. Công nghệ sử dụng')
add_table(
    ['Thành phần', 'Công nghệ'],
    [
        ['Frontend', 'React 19 + TypeScript + Vite + SCSS'],
        ['Backend', 'Node.js + Express.js'],
        ['Database', 'MongoDB + Mongoose ODM'],
        ['Authentication', 'JWT (Access + Refresh Token) + Google OAuth'],
        ['Realtime', 'Socket.IO'],
        ['AI Detection', 'YOLO26n + EfficientNet-B0 (ONNX Runtime)'],
        ['AI Chatbot', 'Groq API (Llama 3.3 70B)'],
        ['File Upload', 'Multer + Sharp (image processing)'],
        ['Deployment', 'VPS + Nginx + PM2'],
    ],
    col_widths=[4, 11]
)

heading2('1.3. Kiến trúc hệ thống')
add_paragraph('Hệ thống sử dụng kiến trúc Client-Server với RESTful API, được mô tả như sau:')
add_paragraph('• Tầng Client (Frontend): React 19 SPA, sử dụng React Router v6, Context API (AuthContext, CartContext), Axios HTTP client, SCSS styling.', size=12)
add_paragraph('• Tầng Server (Backend): Express.js REST API với 18 routes, JWT Authentication middleware, Socket.IO realtime, Multer + Sharp file processing.', size=12)
add_paragraph('• Tầng AI Services: YOLO26n (object detection), EfficientNet-B0 (classification), Groq API Llama 3.3 70B (chatbot).', size=12)
add_paragraph('• Tầng Database: MongoDB với 16 Collections: User, Product, Category, Brand, Order, Service, ServiceCategory, Appointment, Pet, Staff, Review, Promotion, Notification, ChatMessage, Contact, Settings.', size=12)

add_screenshot_placeholder('Sơ đồ kiến trúc hệ thống (Architecture Diagram)')

heading2('1.4. Cấu trúc thư mục dự án')
add_paragraph('Dự án được tổ chức theo cấu trúc sau:')

add_table(
    ['Thư mục / File', 'Mô tả', 'Số files'],
    [
        ['docs/', 'Tài liệu dự án (architecture, test plans, reports)', '9'],
        ['ume-backend/src/controllers/', 'Xử lý business logic', '18'],
        ['ume-backend/src/models/', 'MongoDB Schemas (Mongoose)', '16'],
        ['ume-backend/src/routes/', 'API Endpoint definitions', '18'],
        ['ume-backend/src/middleware/', 'Auth, Upload, Validate', '3'],
        ['ume-backend/src/services/', 'AI Pet Detector, Breed Labels', '2'],
        ['ume-backend/src/sockets/', 'Realtime Notification', '1'],
        ['ume-react/src/components/', 'Navbar, Footer, ChatBot', '3'],
        ['ume-react/src/contexts/', 'AuthContext, CartContext', '2'],
        ['ume-react/src/pages/', 'Tất cả trang giao diện', '30+'],
        ['ume-react/src/guards/', 'Route Guards (Auth, Admin)', '1'],
        ['deploy.sh, setup-vps.sh', 'Scripts triển khai VPS', '2'],
        ['ecosystem.config.js', 'PM2 Configuration', '1'],
        ['nginx-temp.conf', 'Nginx Configuration', '1'],
    ],
    col_widths=[5, 7, 2]
)

add_page_break()

# ═══════════════════════════════════════
# CHƯƠNG 2: CÔNG CỤ PHÁT TRIỂN
# ═══════════════════════════════════════
heading1('CHƯƠNG 2: CÔNG CỤ PHÁT TRIỂN PHẦN MỀM SỬ DỤNG')

heading2('2.1. Visual Studio Code (VS Code)')
add_paragraph('Visual Studio Code là IDE chính được sử dụng cho toàn bộ quá trình phát triển dự án.')
add_paragraph('Các Extensions đã cài đặt:', bold=True)
add_bullet('ESLint: Kiểm tra lỗi code JavaScript/TypeScript tự động')
add_bullet('Prettier: Format code thống nhất cho cả nhóm')
add_bullet('GitLens: Xem lịch sử Git, blame, commit history ngay trong editor')
add_bullet('Atlassian (Jira): Kết nối Jira với VS Code để quản lý tasks')
add_bullet('Thunder Client: Test API trực tiếp trong VS Code')
add_bullet('ES7+ React Snippets: Code snippets giúp tăng tốc viết React')
add_screenshot_placeholder('VS Code với project đã mở + Extensions list')

heading2('2.2. Git & GitHub')
add_paragraph('Git được sử dụng để quản lý phiên bản mã nguồn (version control). GitHub là nền tảng lưu trữ remote repository, hỗ trợ collaboration giữa các thành viên.')
add_bullet('Chiến lược nhánh: Git Flow (main → develop → feature branches)')
add_bullet('Repository: https://github.com/[username]/WepthucungV2')
add_bullet('Tổng cộng: 110 commits, 13 branches, 7 tags')
add_screenshot_placeholder('GitHub Repository overview page')
add_screenshot_placeholder('GitHub Insights → Contributors chart')
add_screenshot_placeholder('GitHub Insights → Network graph (branches)')

heading2('2.3. Jira (Atlassian)')
add_paragraph('Jira được sử dụng để quản lý dự án theo phương pháp Scrum/Agile. Nhóm tạo Epics, User Stories, Tasks và quản lý tiến độ qua Sprint Board.')
add_bullet('Kết nối VS Code qua extension: atlassian.atlascode')
add_bullet('6 Sprints, mỗi Sprint 2 tuần')
add_bullet('Epics cho từng module chức năng')
add_screenshot_placeholder('Jira Board (Sprint view) với các tasks')
add_screenshot_placeholder('Jira Backlog với Epics và Stories')

heading2('2.4. MongoDB Compass')
add_paragraph('MongoDB Compass là công cụ GUI để quản lý database MongoDB, giúp xem, sửa, xóa dữ liệu và kiểm tra collections.')
add_screenshot_placeholder('MongoDB Compass với các collections của dự án')

heading2('2.5. Postman / Thunder Client')
add_paragraph('Postman và Thunder Client được sử dụng để test các API endpoints, bao gồm CRUD operations, Authentication, File upload.')
add_screenshot_placeholder('Postman/Thunder Client với API requests')

heading2('2.6. Node.js & npm')
add_paragraph('Node.js v18+ là runtime cho backend server. npm là package manager cho cả frontend và backend.')
add_paragraph('Packages chính:', bold=True)
add_bullet('Backend: express, mongoose, jsonwebtoken, bcryptjs, socket.io, multer, sharp, onnxruntime-node, groq-sdk')
add_bullet('Frontend: react (v19), react-router-dom, axios, sass, typescript, vite')

heading2('2.7. Công cụ AI')
add_table(
    ['Công cụ', 'Mục đích', 'Chi tiết'],
    [
        ['YOLO26n (ONNX)', 'Object Detection', 'Phát hiện thú cưng trong ảnh, trả về bounding box'],
        ['EfficientNet-B0 (ONNX)', 'Image Classification', 'Phân loại giống chó/mèo (120+ giống)'],
        ['Groq API (Llama 3.3 70B)', 'LLM Chatbot', 'Tư vấn chăm sóc thú cưng thông minh'],
    ],
    col_widths=[4.5, 3.5, 7]
)

heading2('2.8. Deployment Tools')
add_table(
    ['Công cụ', 'Vai trò', 'File cấu hình'],
    [
        ['Nginx', 'Reverse proxy + serve static files', 'nginx-temp.conf'],
        ['PM2', 'Process manager cho Node.js', 'ecosystem.config.js'],
        ['deploy.sh', 'Script tự động triển khai', 'deploy.sh'],
        ['setup-vps.sh', 'Script cài đặt VPS ban đầu', 'setup-vps.sh'],
    ],
    col_widths=[3.5, 6, 5]
)

add_page_break()

# ═══════════════════════════════════════
# CHƯƠNG 3: QUY TRÌNH LÀM VIỆC NHÓM
# ═══════════════════════════════════════
heading1('CHƯƠNG 3: QUY TRÌNH LÀM VIỆC NHÓM (SCRUM)')

heading2('3.1. Phương pháp Agile/Scrum')
add_paragraph('Nhóm áp dụng phương pháp Scrum với các yếu tố:')
add_bullet('Sprint: 2 tuần/sprint × 6 sprints = 12 tuần phát triển')
add_bullet('Sprint Planning: Đầu mỗi sprint, phân công tasks cho từng thành viên')
add_bullet('Daily Standup: Họp nhanh 15 phút mỗi ngày để cập nhật tiến độ')
add_bullet('Sprint Review: Cuối sprint, demo sản phẩm cho cả nhóm')
add_bullet('Sprint Retrospective: Rút kinh nghiệm, cải thiện quy trình')

heading2('3.2. Vai trò trong nhóm')
add_table(
    ['Thành viên', 'Vai trò Scrum', 'Trách nhiệm chính'],
    [
        ['Phạm Minh Vĩ', 'Product Owner / Scrum Master', 'Quản lý backlog, review code, merge branches, DevOps, AI integration'],
        ['Vũ Ngọc Hải', 'Backend Developer', 'Thiết kế database, viết API, middleware, AI services'],
        ['Trương Quốc Duy', 'Frontend Developer', 'Giao diện người dùng (customer-facing pages), UI/UX'],
        ['Nguyễn Cao Minh Trịnh', 'Frontend Developer', 'Admin panel, contexts, guards, hệ thống quản trị'],
        ['Trần Thanh Thúy', 'Tester/QA', 'Viết test plan, test cases, test reports, tài liệu hướng dẫn'],
    ],
    col_widths=[4, 4, 7]
)

heading2('3.3. Quy trình làm việc của 1 Task')
add_paragraph('Mỗi task được thực hiện theo quy trình 10 bước:', bold=True)
steps = [
    'Leader tạo Task trên Jira → Assign cho thành viên phụ trách',
    'Developer nhận task → Chuyển trạng thái "In Progress" trên Jira',
    'Tạo branch mới từ develop: feature/<tên-feature>',
    'Code trên branch feature, commit thường xuyên',
    'Commit với convention: feat/fix/docs/test: <mô tả ngắn gọn>',
    'Hoàn thành → Tạo Pull Request trên GitHub',
    'Leader review code, comment nếu cần sửa',
    'Leader approve → Merge vào branch develop',
    'Tester kiểm thử chức năng trên branch develop',
    'Chuyển trạng thái task → "Done" trên Jira',
]
for i, step in enumerate(steps, 1):
    add_paragraph(f'    Bước {i}: {step}', size=12)

heading2('3.4. Commit Convention')
add_paragraph('Nhóm sử dụng Conventional Commits để đảm bảo lịch sử git nhất quán, dễ đọc:')
add_table(
    ['Prefix', 'Ý nghĩa', 'Ví dụ'],
    [
        ['feat:', 'Tính năng mới', 'feat: create Product model and CRUD controller'],
        ['fix:', 'Sửa lỗi', 'fix: optimize responsive design for mobile'],
        ['docs:', 'Tài liệu', 'docs: add system architecture document'],
        ['test:', 'Kiểm thử', 'test: add Sprint 2 test report - 16/16 passed'],
        ['chore:', 'Công việc chung', 'chore: Sprint 1 code review and cleanup'],
        ['init:', 'Khởi tạo', 'init: setup Node.js + Express backend project'],
    ],
    col_widths=[2, 3, 10]
)

heading2('3.5. Branching Strategy (Git Flow)')
add_paragraph('Nhóm áp dụng mô hình Git Flow với các nhánh:')
add_bullet('main: Nhánh production, chứa code đã hoàn thiện và ổn định')
add_bullet('develop: Nhánh integration, tổng hợp các tính năng mới')
add_bullet('feature/*: Nhánh phát triển tính năng riêng biệt (11 branches)')
add_paragraph('')
add_table(
    ['Branch', 'Mục đích', 'Sprint'],
    [
        ['main', 'Production code', '-'],
        ['develop', 'Integration branch', '-'],
        ['feature/backend-init', 'Khởi tạo backend Express + MongoDB', 'Sprint 1'],
        ['feature/frontend-init', 'Khởi tạo frontend React + Vite', 'Sprint 1'],
        ['feature/auth-system', 'Hệ thống đăng nhập/đăng ký', 'Sprint 2'],
        ['feature/product-management', 'Quản lý sản phẩm, danh mục, thương hiệu', 'Sprint 2'],
        ['feature/order-system', 'Giỏ hàng & Đơn hàng', 'Sprint 3'],
        ['feature/service-booking', 'Dịch vụ & Đặt lịch hẹn', 'Sprint 3'],
        ['feature/pet-marketplace', 'Marketplace thú cưng & Đánh giá', 'Sprint 4'],
        ['feature/notification-system', 'Thông báo realtime Socket.IO', 'Sprint 4'],
        ['feature/ai-detection', 'AI nhận diện giống thú cưng', 'Sprint 5'],
        ['feature/ai-chatbot', 'AI Chatbot tư vấn', 'Sprint 5'],
        ['feature/deployment', 'Triển khai VPS', 'Sprint 6'],
    ],
    col_widths=[5, 6, 2.5]
)

add_screenshot_placeholder('GitHub Branches list')
add_screenshot_placeholder('Git graph (Network) hiển thị branching & merge')

add_page_break()

# ═══════════════════════════════════════
# CHƯƠNG 4: QUẢN LÝ MÃ NGUỒN
# ═══════════════════════════════════════
heading1('CHƯƠNG 4: QUẢN LÝ MÃ NGUỒN VỚI GIT & GITHUB')

heading2('4.1. Thống kê Git Repository')
add_table(
    ['Chỉ số', 'Giá trị'],
    [
        ['Tổng commits', '110'],
        ['Branches', '13 (main, develop, 11 feature branches)'],
        ['Tags', '7 (sprint-1~6-complete, v1.0.0)'],
        ['Thời gian phát triển', '02/02/2026 → 26/04/2026 (12 tuần)'],
        ['Contributors', '5 thành viên'],
    ],
    col_widths=[5, 10]
)

heading2('4.2. Thống kê commits theo thành viên')
add_table(
    ['Thành viên', 'Commits', 'Tỉ lệ', 'Vai trò chính'],
    [
        ['Nguyễn Cao Minh Trịnh', '27', '24.5%', 'Admin pages, Contexts, Guards'],
        ['Phạm Minh Vĩ', '27', '24.5%', 'Project management, Merge, DevOps, AI'],
        ['Vũ Ngọc Hải', '26', '23.6%', 'Backend API, Models, AI Services'],
        ['Trương Quốc Duy', '21', '19.1%', 'Frontend pages, UI Components'],
        ['Trần Thanh Thúy', '9', '8.2%', 'Test Plans, Test Reports, Documentation'],
        ['TỔNG', '110', '100%', ''],
    ],
    col_widths=[5, 2, 2, 6]
)

add_screenshot_placeholder('GitHub → Insights → Contributors (biểu đồ đóng góp từng thành viên)')

heading2('4.3. Tags & Milestones')
add_table(
    ['Tag', 'Ngày', 'Mô tả'],
    [
        ['sprint-1-complete', '15/02/2026', 'Sprint 1 hoàn thành - Nền tảng dự án'],
        ['sprint-2-complete', '01/03/2026', 'Sprint 2 hoàn thành - Xác thực & Sản phẩm'],
        ['sprint-3-complete', '15/03/2026', 'Sprint 3 hoàn thành - Đơn hàng & Dịch vụ'],
        ['sprint-4-complete', '29/03/2026', 'Sprint 4 hoàn thành - Thú cưng & Thông báo'],
        ['sprint-5-complete', '12/04/2026', 'Sprint 5 hoàn thành - AI & Admin Dashboard'],
        ['sprint-6-complete', '25/04/2026', 'Sprint 6 hoàn thành - Triển khai & Hoàn thiện'],
        ['v1.0.0', '26/04/2026', 'Phiên bản phát hành chính thức'],
    ],
    col_widths=[4, 3, 8]
)

add_screenshot_placeholder('GitHub → Tags/Releases')

heading2('4.4. Lịch sử commits chi tiết')

# Sprint 1
heading3('Sprint 1 (02/02 - 15/02/2026): Khởi tạo dự án & Nền tảng')
sprint1_commits = [
    ['02/02', 'Phạm Minh Vĩ', 'Initial project setup - README, .gitignore'],
    ['02/02', 'Phạm Minh Vĩ', 'docs: add system architecture document'],
    ['03/02', 'Vũ Ngọc Hải', 'init: setup Node.js + Express backend project'],
    ['03/02', 'Vũ Ngọc Hải', 'feat: create Express server with MongoDB connection'],
    ['04/02', 'Vũ Ngọc Hải', 'feat: create User model with bcrypt password hashing'],
    ['04/02', 'Vũ Ngọc Hải', 'feat: implement JWT authentication middleware'],
    ['05/02', 'Trương Quốc Duy', 'init: setup React 19 + TypeScript + Vite frontend'],
    ['05/02', 'Vũ Ngọc Hải', 'feat: implement file upload middleware with Sharp'],
    ['05/02', 'Phạm Minh Vĩ', 'Merge feature/backend-init → develop'],
    ['06/02', 'Trương Quốc Duy', 'feat: design responsive Navbar component'],
    ['06/02', 'Trương Quốc Duy', 'feat: design Footer component with shop info'],
    ['07/02', 'Trương Quốc Duy', 'feat: configure React Router v6 and global SCSS'],
    ['07/02', 'Trương Quốc Duy', 'feat: add placeholder SVG images'],
    ['07/02', 'Phạm Minh Vĩ', 'Merge feature/frontend-init → develop'],
    ['08/02', 'Nguyễn Cao Minh Trịnh', 'feat: design Home landing page'],
    ['09/02', 'Nguyễn Cao Minh Trịnh', 'feat: implement AuthContext with JWT'],
    ['09/02', 'Nguyễn Cao Minh Trịnh', 'feat: implement CartContext with localStorage'],
    ['10/02', 'Nguyễn Cao Minh Trịnh', 'feat: create route Guards and API service config'],
    ['11/02', 'Trần Thanh Thúy', 'docs: create comprehensive test plan'],
    ['14/02', 'Trần Thanh Thúy', 'docs: add Sprint 1 test report - 8/8 passed'],
    ['15/02', 'Phạm Minh Vĩ', 'chore: Sprint 1 code review and cleanup'],
]
add_table(['Ngày', 'Tác giả', 'Commit Message'], sprint1_commits, col_widths=[2, 4, 9])
add_paragraph('🏷️ Tag: sprint-1-complete', bold=True, size=12)

# Sprint 2
heading3('Sprint 2 (16/02 - 01/03/2026): Xác thực & Quản lý sản phẩm')
sprint2_commits = [
    ['16/02', 'Vũ Ngọc Hải', 'feat: implement Auth Controller - register, login, logout'],
    ['16/02', 'Vũ Ngọc Hải', 'feat: implement User Controller - profile management'],
    ['17/02', 'Trương Quốc Duy', 'feat: design Login page with form validation'],
    ['17/02', 'Trương Quốc Duy', 'feat: design Register page'],
    ['18/02', 'Nguyễn Cao Minh Trịnh', 'feat: implement Google OAuth callback handler'],
    ['18/02', 'Nguyễn Cao Minh Trịnh', 'feat: design Profile page with avatar upload'],
    ['19/02', 'Phạm Minh Vĩ', 'Merge feature/auth-system → develop'],
    ['19/02', 'Vũ Ngọc Hải', 'feat: create Product model + CRUD controller'],
    ['20/02', 'Vũ Ngọc Hải', 'feat: create Category model with hierarchical support'],
    ['20/02', 'Vũ Ngọc Hải', 'feat: create Brand model and controller'],
    ['21/02', 'Trương Quốc Duy', 'feat: design Products listing page with grid layout'],
    ['21/02', 'Trương Quốc Duy', 'feat: design Product Detail page'],
    ['22/02', 'Nguyễn Cao Minh Trịnh', 'feat: design Admin Layout with sidebar navigation'],
    ['22/02', 'Nguyễn Cao Minh Trịnh', 'feat: design Admin Product management page'],
    ['23/02', 'Nguyễn Cao Minh Trịnh', 'feat: design Admin Categories and Brands pages'],
    ['24/02', 'Phạm Minh Vĩ', 'Merge feature/product-management → develop'],
    ['25/02', 'Phạm Minh Vĩ', 'feat: integrate Google OAuth with Passport.js'],
    ['27/02', 'Trần Thanh Thúy', 'test: auth and product test cases - 16/16 passed'],
    ['28/02', 'Trần Thanh Thúy', 'docs: add Sprint 2 test report'],
    ['01/03', 'Phạm Minh Vĩ', 'chore: Sprint 2 review'],
]
add_table(['Ngày', 'Tác giả', 'Commit Message'], sprint2_commits, col_widths=[2, 4, 9])
add_paragraph('🏷️ Tag: sprint-2-complete', bold=True, size=12)

# Sprint 3
heading3('Sprint 3 (02/03 - 15/03/2026): Giỏ hàng, Đơn hàng & Dịch vụ')
sprint3_commits = [
    ['02/03', 'Vũ Ngọc Hải', 'feat: create Order model with status workflow'],
    ['02/03', 'Phạm Minh Vĩ', 'feat: create Promotion model'],
    ['03/03', 'Trương Quốc Duy', 'feat: design Cart page'],
    ['03/03', 'Trương Quốc Duy', 'feat: design Checkout page'],
    ['04/03', 'Trương Quốc Duy', 'feat: design Checkout Success page'],
    ['04/03', 'Nguyễn Cao Minh Trịnh', 'feat: design My Orders page'],
    ['05/03', 'Nguyễn Cao Minh Trịnh', 'feat: design Admin Orders management'],
    ['05/03', 'Phạm Minh Vĩ', 'Merge feature/order-system → develop'],
    ['06/03', 'Vũ Ngọc Hải', 'feat: create Service model and controller'],
    ['06/03', 'Vũ Ngọc Hải', 'feat: create Appointment model'],
    ['07/03', 'Vũ Ngọc Hải', 'feat: create Staff model with schedule'],
    ['07/03', 'Trương Quốc Duy', 'feat: design Services listing page'],
    ['08/03', 'Trương Quốc Duy', 'feat: design Service Detail page'],
    ['08/03', 'Nguyễn Cao Minh Trịnh', 'feat: design Booking page'],
    ['09/03', 'Nguyễn Cao Minh Trịnh', 'feat: design My Appointments page'],
    ['09/03', 'Nguyễn Cao Minh Trịnh', 'feat: design Admin Appointments management'],
    ['10/03', 'Phạm Minh Vĩ', 'Merge feature/service-booking → develop'],
    ['10/03', 'Nguyễn Cao Minh Trịnh', 'feat: design Admin Promotions management'],
    ['12/03', 'Trần Thanh Thúy', 'test: Sprint 3 test report - 14/14 passed'],
    ['15/03', 'Phạm Minh Vĩ', 'chore: Sprint 3 review'],
]
add_table(['Ngày', 'Tác giả', 'Commit Message'], sprint3_commits, col_widths=[2, 4, 9])
add_paragraph('🏷️ Tag: sprint-3-complete', bold=True, size=12)

# Sprint 4
heading3('Sprint 4 (16/03 - 29/03/2026): Thú cưng, Đánh giá & Thông báo')
sprint4_commits = [
    ['16/03', 'Vũ Ngọc Hải', 'feat: create Pet model with marketplace listings'],
    ['16/03', 'Vũ Ngọc Hải', 'feat: create Review model with multi-target support'],
    ['17/03', 'Vũ Ngọc Hải', 'feat: create Contact model and controller'],
    ['17/03', 'Vũ Ngọc Hải', 'feat: create ChatMessage model'],
    ['18/03', 'Trương Quốc Duy', 'feat: design Pets marketplace page'],
    ['18/03', 'Trương Quốc Duy', 'feat: design Pet Detail page'],
    ['19/03', 'Trương Quốc Duy', 'feat: design Contact page'],
    ['19/03', 'Nguyễn Cao Minh Trịnh', 'feat: design My Pets page'],
    ['20/03', 'Nguyễn Cao Minh Trịnh', 'feat: design Admin Pets management'],
    ['20/03', 'Nguyễn Cao Minh Trịnh', 'feat: design Admin Staff management'],
    ['20/03', 'Nguyễn Cao Minh Trịnh', 'feat: design Admin Reviews moderation'],
    ['21/03', 'Phạm Minh Vĩ', 'Merge feature/pet-marketplace → develop'],
    ['21/03', 'Phạm Minh Vĩ', 'feat: implement realtime notification (Socket.IO)'],
    ['22/03', 'Phạm Minh Vĩ', 'Merge feature/notification-system → develop'],
    ['22/03', 'Nguyễn Cao Minh Trịnh', 'feat: design Admin Users management'],
    ['22/03', 'Nguyễn Cao Minh Trịnh', 'feat: design Admin Contacts management'],
    ['25/03', 'Trần Thanh Thúy', 'test: Sprint 4 test report - 14/14 passed'],
    ['29/03', 'Phạm Minh Vĩ', 'chore: Sprint 4 review'],
]
add_table(['Ngày', 'Tác giả', 'Commit Message'], sprint4_commits, col_widths=[2, 4, 9])
add_paragraph('🏷️ Tag: sprint-4-complete', bold=True, size=12)

# Sprint 5
heading3('Sprint 5 (30/03 - 12/04/2026): AI Features & Admin Dashboard')
sprint5_commits = [
    ['30/03', 'Vũ Ngọc Hải', 'feat: implement ONNX Runtime pet detector (YOLO26n)'],
    ['30/03', 'Vũ Ngọc Hải', 'feat: add breed classification labels (120+ breeds)'],
    ['31/03', 'Phạm Minh Vĩ', 'feat: create AI Controller - detect-pets API'],
    ['31/03', 'Trương Quốc Duy', 'feat: design Pet Recognition page'],
    ['01/04', 'Phạm Minh Vĩ', 'Merge feature/ai-detection → develop'],
    ['01/04', 'Vũ Ngọc Hải', 'feat: integrate Groq API (Llama 3.3 70B) chatbot'],
    ['02/04', 'Trương Quốc Duy', 'feat: design ChatBot floating widget'],
    ['02/04', 'Phạm Minh Vĩ', 'Merge feature/ai-chatbot → develop'],
    ['03/04', 'Vũ Ngọc Hải', 'feat: Admin Controller with dashboard metrics'],
    ['03/04', 'Vũ Ngọc Hải', 'feat: create Settings model and controller'],
    ['04/04', 'Nguyễn Cao Minh Trịnh', 'feat: design Admin Dashboard with KPI cards'],
    ['04/04', 'Nguyễn Cao Minh Trịnh', 'feat: design Admin Reports page'],
    ['05/04', 'Nguyễn Cao Minh Trịnh', 'feat: design Admin Services management'],
    ['05/04', 'Nguyễn Cao Minh Trịnh', 'feat: design Admin Settings page'],
    ['08/04', 'Trần Thanh Thúy', 'test: Sprint 5 test report - 16/16 passed'],
    ['12/04', 'Phạm Minh Vĩ', 'chore: Sprint 5 review'],
]
add_table(['Ngày', 'Tác giả', 'Commit Message'], sprint5_commits, col_widths=[2, 4, 9])
add_paragraph('🏷️ Tag: sprint-5-complete', bold=True, size=12)

# Sprint 6
heading3('Sprint 6 (13/04 - 26/04/2026): Triển khai & Hoàn thiện')
sprint6_commits = [
    ['13/04', 'Phạm Minh Vĩ', 'feat: add VPS deployment scripts'],
    ['13/04', 'Phạm Minh Vĩ', 'feat: create database seed script'],
    ['14/04', 'Phạm Minh Vĩ', 'Merge feature/deployment → develop'],
    ['14/04', 'Vũ Ngọc Hải', 'fix: optimize API performance - MongoDB indexes'],
    ['15/04', 'Vũ Ngọc Hải', 'fix: security review - rate limiting, XSS protection'],
    ['15/04', 'Vũ Ngọc Hải', 'fix: add data validation middleware'],
    ['16/04', 'Trương Quốc Duy', 'fix: optimize responsive design for mobile'],
    ['16/04', 'Trương Quốc Duy', 'fix: add lazy loading and code splitting'],
    ['17/04', 'Nguyễn Cao Minh Trịnh', 'fix: improve Admin dashboard UX'],
    ['17/04', 'Nguyễn Cao Minh Trịnh', 'fix: final UI polish'],
    ['20/04', 'Trần Thanh Thúy', 'test: Final Test Report - 77/77 passed'],
    ['21/04', 'Trần Thanh Thúy', 'docs: add User Manual'],
    ['22/04', 'Phạm Minh Vĩ', 'docs: update README'],
    ['25/04', 'Phạm Minh Vĩ', 'chore: final code review and Sprint 6 completion'],
    ['26/04', 'Phạm Minh Vĩ', 'Merge develop → main - v1.0 release'],
]
add_table(['Ngày', 'Tác giả', 'Commit Message'], sprint6_commits, col_widths=[2, 4, 9])
add_paragraph('🏷️ Tags: sprint-6-complete, v1.0.0', bold=True, size=12)

add_screenshot_placeholder('GitHub commit history page')

add_page_break()

# ═══════════════════════════════════════
# CHƯƠNG 5: PHÂN CÔNG CÔNG VIỆC
# ═══════════════════════════════════════
heading1('CHƯƠNG 5: PHÂN CÔNG CÔNG VIỆC & TIẾN ĐỘ THEO SPRINT')

heading2('5.1. Phân công chi tiết từng thành viên')

heading3('Phạm Minh Vĩ - Leader (27 commits)')
add_table(
    ['Sprint', 'Công việc'],
    [
        ['Sprint 1', 'Khởi tạo project, README, Architecture docs, Merge branches'],
        ['Sprint 2', 'Google OAuth integration, Code review, Merge branches'],
        ['Sprint 3', 'Promotion model, Merge order-system & service-booking'],
        ['Sprint 4', 'Socket.IO notification system, Merge branches'],
        ['Sprint 5', 'AI Controller API endpoint, Merge AI branches'],
        ['Sprint 6', 'VPS deployment scripts, Seed data, Final release merge'],
    ],
    col_widths=[2.5, 12.5]
)

heading3('Vũ Ngọc Hải - Backend Developer (26 commits)')
add_table(
    ['Sprint', 'Công việc'],
    [
        ['Sprint 1', 'Express server, User model, JWT middleware, Upload middleware'],
        ['Sprint 2', 'Auth Controller, User Controller, Product/Category/Brand models'],
        ['Sprint 3', 'Order model, Service/Appointment/Staff models & controllers'],
        ['Sprint 4', 'Pet/Review/Contact/ChatMessage models & controllers'],
        ['Sprint 5', 'ONNX pet detector, Breed labels, Groq API chatbot, Admin/Settings'],
        ['Sprint 6', 'API optimization, Security review, Data validation middleware'],
    ],
    col_widths=[2.5, 12.5]
)

heading3('Trương Quốc Duy - Frontend Developer (21 commits)')
add_table(
    ['Sprint', 'Công việc'],
    [
        ['Sprint 1', 'React init, Navbar, Footer, Router configuration, Global styles'],
        ['Sprint 2', 'Login, Register, Products listing, Product Detail pages'],
        ['Sprint 3', 'Cart, Checkout, Checkout Success, Services, Service Detail pages'],
        ['Sprint 4', 'Pets marketplace, Pet Detail, Contact pages'],
        ['Sprint 5', 'Pet Recognition page (AI), ChatBot floating widget'],
        ['Sprint 6', 'Responsive optimization, Lazy loading, Code splitting'],
    ],
    col_widths=[2.5, 12.5]
)

heading3('Nguyễn Cao Minh Trịnh - Frontend Developer (27 commits)')
add_table(
    ['Sprint', 'Công việc'],
    [
        ['Sprint 1', 'Home page, AuthContext, CartContext, Guards, API service config'],
        ['Sprint 2', 'Google OAuth callback, Profile, Admin Layout, Admin Products/Categories/Brands'],
        ['Sprint 3', 'My Orders, Admin Orders, Booking, My Appointments, Admin Appointments, Admin Promotions'],
        ['Sprint 4', 'My Pets, Admin Pets/Staff/Reviews/Users/Contacts management pages'],
        ['Sprint 5', 'Admin Dashboard, Reports, Services, Settings pages'],
        ['Sprint 6', 'Admin UX improvement, Final UI polish - spacing, colors, animations'],
    ],
    col_widths=[2.5, 12.5]
)

heading3('Trần Thanh Thúy - Tester/QA (9 commits)')
add_table(
    ['Sprint', 'Công việc'],
    [
        ['Sprint 1', 'Test Plan tổng thể cho tất cả modules, Test Report Sprint 1 (8 TC)'],
        ['Sprint 2', 'Authentication Test Cases chi tiết (16 TC), Test Report Sprint 2'],
        ['Sprint 3', 'Test Report Sprint 3 - Orders & Appointments (14 TC)'],
        ['Sprint 4', 'Test Report Sprint 4 - Pets, Reviews, Notifications (14 TC)'],
        ['Sprint 5', 'Test Report Sprint 5 - AI Detection, Chatbot, Admin (16 TC)'],
        ['Sprint 6', 'Final Test Report tổng hợp (77 TC), User Manual hướng dẫn sử dụng'],
    ],
    col_widths=[2.5, 12.5]
)

heading2('5.2. Timeline dự án')
add_table(
    ['Sprint', 'Thời gian', 'Nội dung chính', 'Kết quả'],
    [
        ['Sprint 1', '02/02 - 15/02', 'Khởi tạo dự án & Nền tảng', '21 commits, 2 branches merged'],
        ['Sprint 2', '16/02 - 01/03', 'Xác thực & Quản lý sản phẩm', '20 commits, 2 branches merged'],
        ['Sprint 3', '02/03 - 15/03', 'Giỏ hàng, Đơn hàng & Dịch vụ', '20 commits, 2 branches merged'],
        ['Sprint 4', '16/03 - 29/03', 'Thú cưng, Đánh giá & Thông báo', '18 commits, 2 branches merged'],
        ['Sprint 5', '30/03 - 12/04', 'AI Features & Admin Dashboard', '16 commits, 2 branches merged'],
        ['Sprint 6', '13/04 - 26/04', 'Triển khai & Hoàn thiện', '15 commits, 1 branch merged + release'],
    ],
    col_widths=[2, 3, 5, 5]
)

add_screenshot_placeholder('Jira Sprint Report / Burndown Chart')

add_page_break()

# ═══════════════════════════════════════
# CHƯƠNG 6: KIỂM THỬ
# ═══════════════════════════════════════
heading1('CHƯƠNG 6: KIỂM THỬ PHẦN MỀM')

heading2('6.1. Kế hoạch kiểm thử')
add_paragraph('Phương pháp kiểm thử:', bold=True)
add_bullet('Manual Testing: Kiểm thử giao diện UI/UX trên trình duyệt')
add_bullet('API Testing: Sử dụng Postman kiểm thử tất cả API endpoints')
add_bullet('Cross-browser Testing: Chrome, Firefox, Edge, Safari')
add_bullet('Responsive Testing: Desktop, Tablet, Mobile viewports')

add_paragraph('Môi trường kiểm thử:', bold=True)
add_bullet('OS: Windows 11')
add_bullet('Browser: Chrome 120+, Firefox 120+, Edge 120+, Safari 17+')
add_bullet('Node.js: v18+')
add_bullet('MongoDB: v7+')

heading2('6.2. Tổng hợp kết quả theo Sprint')
add_table(
    ['Sprint', 'Module', 'Test Cases', 'Pass', 'Fail', 'Bugs Fixed'],
    [
        ['Sprint 1', 'Nền tảng (Home, Nav, Auth, DB)', '8', '8', '0', '0'],
        ['Sprint 2', 'Authentication + Products', '16', '16', '0', '2'],
        ['Sprint 3', 'Orders + Services/Appointments', '14', '14', '0', '2'],
        ['Sprint 4', 'Pets + Reviews + Notifications', '14', '14', '0', '1'],
        ['Sprint 5', 'AI Detection + Chatbot + Admin', '16', '16', '0', '0'],
        ['Sprint 6', 'Regression + Performance + Security', '77', '77', '0', '0'],
    ],
    col_widths=[2, 5, 2, 1.5, 1.5, 2]
)

heading2('6.3. Kết quả kiểm thử cuối cùng (Regression Test)')
add_table(
    ['Module', 'Test Cases', 'Pass', 'Fail'],
    [
        ['Authentication', '13', '13', '0'],
        ['Products', '8', '8', '0'],
        ['Orders', '10', '10', '0'],
        ['Services & Appointments', '8', '8', '0'],
        ['Pets & Marketplace', '6', '6', '0'],
        ['Reviews', '5', '5', '0'],
        ['Notifications', '4', '4', '0'],
        ['AI Pet Detection', '7', '7', '0'],
        ['AI Chatbot', '5', '5', '0'],
        ['Admin Dashboard', '6', '6', '0'],
        ['Contact', '3', '3', '0'],
        ['Settings', '2', '2', '0'],
        ['TỔNG', '77', '77', '0'],
    ],
    col_widths=[5, 3, 3, 3]
)

heading2('6.4. Kiểm thử hiệu năng')
add_table(
    ['Chỉ số', 'Kết quả', 'Tiêu chuẩn', 'Đạt'],
    [
        ['Tải trang Home', '1.2s', '< 3s', '✅ PASS'],
        ['API response (trung bình)', '120ms', '< 500ms', '✅ PASS'],
        ['Upload hình ảnh', '2.1s', '< 5s', '✅ PASS'],
        ['AI Detection', '3.5s', '< 10s', '✅ PASS'],
    ],
    col_widths=[5, 3, 3, 3]
)

heading2('6.5. Kiểm thử bảo mật')
add_table(
    ['Hạng mục bảo mật', 'Kết quả'],
    [
        ['XSS injection', 'Đã bảo vệ (input sanitization)'],
        ['SQL/NoSQL injection', 'Đã bảo vệ (Mongoose validation)'],
        ['CSRF protection', 'Đã bật'],
        ['JWT token security', 'Đã xác minh (access + refresh token)'],
        ['File upload validation', 'Đã xác minh (type + size check)'],
        ['Rate limiting', 'Đã kích hoạt'],
    ],
    col_widths=[5, 10]
)

heading2('6.6. Kiểm thử trình duyệt')
add_table(
    ['Trình duyệt', 'Desktop', 'Mobile', 'Kết quả'],
    [
        ['Chrome 120+', 'OK', 'OK', '✅ PASS'],
        ['Firefox 120+', 'OK', 'OK', '✅ PASS'],
        ['Edge 120+', 'OK', 'OK', '✅ PASS'],
        ['Safari 17+', 'OK', 'OK', '✅ PASS'],
    ],
    col_widths=[4, 3, 3, 3]
)

add_page_break()

# ═══════════════════════════════════════
# CHƯƠNG 7: TRIỂN KHAI
# ═══════════════════════════════════════
heading1('CHƯƠNG 7: TRIỂN KHAI & VẬN HÀNH')

heading2('7.1. Kiến trúc triển khai')
add_paragraph('Hệ thống được triển khai trên VPS với kiến trúc:')
add_bullet('Client (Browser) → Nginx (Port 80/443) → Node.js Express (Port 5000) → MongoDB (Port 27017)')
add_bullet('Nginx đảm nhận: Reverse proxy, serve static files (React build), SSL termination')
add_bullet('PM2 đảm nhận: Process management, auto-restart, clustering, log management')

add_screenshot_placeholder('Sơ đồ kiến trúc triển khai')

heading2('7.2. Quy trình CI/CD')
add_paragraph('Quy trình triển khai tự động:', bold=True)
steps_deploy = [
    'Developer push code lên GitHub (branch develop)',
    'Leader review và merge vào branch main',
    'SSH vào VPS → Chạy lệnh bash deploy.sh',
    'Script tự động: git pull → npm install → npm run build → pm2 restart',
    'Nginx serve frontend build → proxy API requests đến backend',
]
for i, step in enumerate(steps_deploy, 1):
    add_paragraph(f'    Bước {i}: {step}', size=12)

heading2('7.3. File cấu hình')
add_table(
    ['File', 'Mục đích', 'Nội dung chính'],
    [
        ['deploy.sh', 'Script triển khai tự động', 'git pull, npm install, build, pm2 restart'],
        ['setup-vps.sh', 'Cài đặt VPS lần đầu', 'Install Node.js, MongoDB, Nginx, PM2'],
        ['ecosystem.config.js', 'PM2 Configuration', 'App name, script path, env variables'],
        ['nginx-temp.conf', 'Nginx Configuration', 'Server block, proxy_pass, static files'],
    ],
    col_widths=[4, 4, 7]
)

add_page_break()

# ═══════════════════════════════════════
# CHƯƠNG 8: KẾT LUẬN
# ═══════════════════════════════════════
heading1('CHƯƠNG 8: KẾT LUẬN')

heading2('8.1. Kết quả đạt được')
add_bullet('Hoàn thành 100% chức năng theo yêu cầu đề tài')
add_bullet('110 commits từ 5 thành viên trên 13 branches, theo đúng quy trình Git Flow')
add_bullet('77 test cases - tất cả PASSED (regression, performance, security, cross-browser)')
add_bullet('Áp dụng quy trình Scrum với 6 sprints, mỗi sprint 2 tuần')
add_bullet('Sử dụng đầy đủ các công cụ phát triển: VS Code, Git, GitHub, Jira, MongoDB Compass, Postman')
add_bullet('Tích hợp AI: YOLO26n + EfficientNet (nhận diện thú cưng) + Groq API (chatbot)')
add_bullet('Triển khai thành công trên VPS với Nginx + PM2')

heading2('8.2. Bài học kinh nghiệm')
add_paragraph('Qua quá trình phát triển dự án, nhóm rút ra các bài học quan trọng:')
add_bullet('Git Flow giúp quản lý code hiệu quả, tránh xung đột khi nhiều người làm việc')
add_bullet('Conventional Commits giúp lịch sử git dễ đọc, dễ theo dõi tiến độ')
add_bullet('Feature branches cho phép nhiều thành viên làm việc song song trên các tính năng khác nhau')
add_bullet('Code review trước khi merge đảm bảo chất lượng code và chia sẻ kiến thức')
add_bullet('Testing theo Sprint giúp phát hiện lỗi sớm, dễ fix và không ảnh hưởng deadline')
add_bullet('Scrum ceremonies (Planning, Standup, Review, Retro) giúp cả nhóm đồng bộ và cải thiện liên tục')

heading2('8.3. Hướng phát triển')
add_bullet('Thêm thanh toán online: VNPay, MoMo, ZaloPay')
add_bullet('Phát triển Mobile app với React Native')
add_bullet('CI/CD tự động với GitHub Actions')
add_bullet('Monitoring với Grafana + Prometheus')
add_bullet('Microservices architecture cho khả năng mở rộng')

add_page_break()

# ═══════════════════════════════════════
# PHỤ LỤC
# ═══════════════════════════════════════
heading1('PHỤ LỤC')

heading2('A. Danh sách Screenshot cần chụp cho báo cáo')
add_paragraph('Các vị trí đánh dấu [Chèn screenshot: ...] trong báo cáo cần được thay thế bằng ảnh chụp thực tế:', italic=True)

screenshots = [
    ['1', 'VS Code với project đã mở + Extensions', 'VS Code'],
    ['2', 'GitHub Repository overview', 'GitHub'],
    ['3', 'GitHub Insights → Contributors chart', 'GitHub'],
    ['4', 'GitHub Insights → Network graph', 'GitHub'],
    ['5', 'GitHub Branches list', 'GitHub'],
    ['6', 'GitHub Tags/Releases', 'GitHub'],
    ['7', 'GitHub commit history', 'GitHub'],
    ['8', 'Git graph hiển thị branching & merge', 'GitHub / GitLens'],
    ['9', 'Jira Board (Sprint view)', 'Jira'],
    ['10', 'Jira Backlog', 'Jira'],
    ['11', 'Jira Sprint Report / Burndown Chart', 'Jira'],
    ['12', 'MongoDB Compass collections', 'MongoDB Compass'],
    ['13', 'Postman API requests', 'Postman'],
    ['14', 'Sơ đồ kiến trúc hệ thống', 'Draw.io / tự vẽ'],
    ['15', 'Sơ đồ kiến trúc triển khai', 'Draw.io / tự vẽ'],
    ['16', 'Trang Home', 'Browser'],
    ['17', 'Trang Login/Register', 'Browser'],
    ['18', 'Trang Products', 'Browser'],
    ['19', 'Trang Services', 'Browser'],
    ['20', 'Trang Booking', 'Browser'],
    ['21', 'Trang Pets marketplace', 'Browser'],
    ['22', 'AI Pet Recognition', 'Browser'],
    ['23', 'AI Chatbot', 'Browser'],
    ['24', 'Admin Dashboard', 'Browser'],
    ['25', 'Giao diện Mobile responsive', 'Browser (DevTools)'],
]
add_table(['#', 'Nội dung', 'Nguồn'], screenshots, col_widths=[1, 9, 4])

heading2('B. Thông tin Repository')
add_bullet('GitHub: https://github.com/[username]/WepthucungV2')
add_bullet('Branches: 13 branches (main, develop, 11 feature branches)')
add_bullet('Tags: 7 tags (sprint-1~6-complete, v1.0.0)')
add_bullet('Commits: 110 commits từ 5 thành viên')

# ═══════════════════════════════════════
# INSERT DANH MỤC HÌNH ẢNH at the saved position
# ═══════════════════════════════════════

# Build figure list elements to insert
from docx.oxml import OxmlElement

fig_elements = []

# Title
fig_title = OxmlElement('w:p')
fig_pPr = OxmlElement('w:pPr')
fig_jc = OxmlElement('w:jc')
fig_jc.set(qn('w:val'), 'center')
fig_pPr.append(fig_jc)
fig_spacing = OxmlElement('w:spacing')
fig_spacing.set(qn('w:after'), '240')
fig_pPr.append(fig_spacing)
fig_title.append(fig_pPr)
fig_run = OxmlElement('w:r')
fig_rPr = OxmlElement('w:rPr')
fig_b = OxmlElement('w:b')
fig_rPr.append(fig_b)
fig_sz = OxmlElement('w:sz')
fig_sz.set(qn('w:val'), '32')  # 16pt
fig_rPr.append(fig_sz)
fig_rFonts = OxmlElement('w:rFonts')
fig_rFonts.set(qn('w:ascii'), 'Times New Roman')
fig_rFonts.set(qn('w:hAnsi'), 'Times New Roman')
fig_rPr.append(fig_rFonts)
fig_run.append(fig_rPr)
fig_t = OxmlElement('w:t')
fig_t.text = 'DANH M\u1ee4C H\u00ccNH \u1ea2NH'
fig_run.append(fig_t)
fig_title.append(fig_run)
fig_elements.append(fig_title)

# Each figure entry
for fig_text in figure_list:
    fp = OxmlElement('w:p')
    fpPr = OxmlElement('w:pPr')
    fp_spacing = OxmlElement('w:spacing')
    fp_spacing.set(qn('w:after'), '40')
    fpPr.append(fp_spacing)
    fp.append(fpPr)
    fr = OxmlElement('w:r')
    frPr = OxmlElement('w:rPr')
    fr_sz = OxmlElement('w:sz')
    fr_sz.set(qn('w:val'), '26')  # 13pt
    frPr.append(fr_sz)
    fr_rFonts = OxmlElement('w:rFonts')
    fr_rFonts.set(qn('w:ascii'), 'Times New Roman')
    fr_rFonts.set(qn('w:hAnsi'), 'Times New Roman')
    frPr.append(fr_rFonts)
    fr.append(frPr)
    ft = OxmlElement('w:t')
    ft.text = fig_text
    fr.append(ft)
    fp.append(fr)
    fig_elements.append(fp)

# Insert at saved position
body = doc.element.body
children = list(body)
ref_element = children[figure_list_insert_index] if figure_list_insert_index < len(children) else None
for elem in fig_elements:
    if ref_element is not None:
        body.insert(body.index(ref_element), elem)
    else:
        body.append(elem)

print(f"Da them {len(figure_list)} hinh anh vao Danh muc Hinh anh")

# ═══════════════════════════════════════
# ADD PAGE NUMBERS
# ═══════════════════════════════════════
add_page_number(doc)
print("Da them so trang vao footer")

# ═══════════════════════════════════════
# SAVE
# ═══════════════════════════════════════
output_path = os.path.join(
    r"C:\Báo Cáo Đồ Án Công Nghệ Phát Triển Phần Mềm",
    "BAO_CAO_CONG_CU_PHAT_TRIEN_PHAN_MEM_V2.docx"
)
doc.save(output_path)
print(f"\nDa tao file Word thanh cong: {output_path}")
print(f"So trang uoc tinh: ~35-40 trang")
print(f"Tong so hinh: {figure_counter[0]} hinh")
