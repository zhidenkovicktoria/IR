const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
        Header, Footer, AlignmentType, HeadingLevel, BorderStyle, WidthType,
        ShadingType, PageNumber, PageBreak, LevelFormat } = require('docx');
const fs = require('fs');

const border = { style: BorderStyle.SINGLE, size: 1, color: "CCCCCC" };
const borders = { top: border, bottom: border, left: border, right: border };
const headerShading = { fill: "D5E8F0", type: ShadingType.CLEAR };

function makeTable(headers, rows) {
  const colCount = headers.length;
  const colWidth = Math.floor(9360 / colCount);
  const colWidths = Array(colCount).fill(colWidth);
  const headerRow = new TableRow({
    children: headers.map(h => new TableCell({
      borders, width: { size: colWidth, type: WidthType.DXA },
      shading: headerShading,
      margins: { top: 60, bottom: 60, left: 80, right: 80 },
      children: [new Paragraph({ children: [new TextRun({ text: h, bold: true, size: 20, font: "Arial" })] })]
    }))
  });
  const dataRows = rows.map(row => new TableRow({
    children: row.map(cell => new TableCell({
      borders, width: { size: colWidth, type: WidthType.DXA },
      margins: { top: 40, bottom: 40, left: 80, right: 80 },
      children: [new Paragraph({ children: [new TextRun({ text: String(cell), size: 20, font: "Arial" })] })]
    }))
  }));
  return new Table({ width: { size: 9360, type: WidthType.DXA }, columnWidths: colWidths, rows: [headerRow, ...dataRows] });
}

const doc = new Document({
  styles: {
    default: { document: { run: { font: "Arial", size: 24 } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 32, bold: true, font: "Arial" },
        paragraph: { spacing: { before: 360, after: 200 }, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 26, bold: true, font: "Arial" },
        paragraph: { spacing: { before: 280, after: 140 }, outlineLevel: 1 } },
    ]
  },
  numbering: {
    config: [{ reference: "bullets", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] }]
  },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1134, right: 850, bottom: 1134, left: 1134 } } },
    headers: { default: new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [new TextRun({ text: "Информационный поиск — Жиденко В.А.", size: 18, italics: true, font: "Arial", color: "666666" })] })] }) },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: "Стр. ", size: 18, font: "Arial" }), new TextRun({ children: [PageNumber.CURRENT], size: 18, font: "Arial" })] })] }) },
    children: [
      new Paragraph({ spacing: { before: 400 }, alignment: AlignmentType.CENTER, children: [new TextRun({ text: "МИНИСТЕРСТВО НАУКИ И ВЫСШЕГО ОБРАЗОВАНИЯ", size: 22, font: "Arial" })] }),
      new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: "РОССИЙСКОЙ ФЕДЕРАЦИИ", size: 22, font: "Arial" })] }),
      new Paragraph({ spacing: { before: 200 }, alignment: AlignmentType.CENTER, children: [new TextRun({ text: "Московский авиационный институт", size: 24, bold: true, font: "Arial" })] }),
      new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: "(национальный исследовательский университет)", size: 20, font: "Arial" })] }),
      new Paragraph({ spacing: { before: 600 }, alignment: AlignmentType.CENTER, children: [new TextRun({ text: "ОТЧЁТ", size: 36, bold: true, font: "Arial" })] }),
      new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: "по лабораторным работам №1–7", size: 28, font: "Arial" })] }),
      new Paragraph({ spacing: { before: 100 }, alignment: AlignmentType.CENTER, children: [new TextRun({ text: "по дисциплине «Информационный поиск»", size: 26, font: "Arial" })] }),
      new Paragraph({ spacing: { before: 800 }, children: [new TextRun({ text: "Выполнила: ", size: 24, font: "Arial" }), new TextRun({ text: "Жиденко Виктория Александровна", size: 24, bold: true, font: "Arial" })] }),
      new Paragraph({ children: [new TextRun({ text: "Группа: М8О-407Б-23", size: 24, font: "Arial" })] }),
      new Paragraph({ spacing: { before: 300 }, children: [new TextRun({ text: "Проверил: ___________________________", size: 24, font: "Arial" })] }),
      new Paragraph({ spacing: { before: 150 }, children: [new TextRun({ text: "Оценка: ________    Дата: ______________", size: 24, font: "Arial" })] }),
      new Paragraph({ spacing: { before: 800 }, alignment: AlignmentType.CENTER, children: [new TextRun({ text: "Москва, 2026", size: 24, font: "Arial" })] }),
      new Paragraph({ children: [new PageBreak()] }),

      new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun("Важное примечание о реализации")] }),
      new Paragraph({ children: [new TextRun("В соответствии с требованиями курса основные компоненты поисковой системы реализованы на C/C++:")] }),
      new Paragraph({ numbering: { reference: "bullets", level: 0 }, children: [new TextRun("cpp_core/ — индексатор и булев поиск (собственные структуры индекса без STL-контейнеров).")] }),
      new Paragraph({ numbering: { reference: "bullets", level: 0 }, children: [new TextRun("lab4_cpp/ — стемминг на C++17.")] }),
      new Paragraph({ children: [new TextRun("Python используется только для обвязки и выкачки (lab1 — извлечение текста, lab2 — краулер), что разрешено требованиями.")] }),
      new Paragraph({ spacing: { before: 200 }, children: [new TextRun("Сборка C++: g++ -std=c++17 -Iinclude -o indexer src/*.cpp (см. cpp_core/README.md).")] }),

      new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun("1. Лабораторная работа №1. Добыча корпуса")] }),
      new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun("Задание и метод")] }),
      new Paragraph({ children: [new TextRun("Источники: русскоязычная Википедия и Habr.com. Извлечение текста — Python + BeautifulSoup (обвязка). Статистика по примерам: 5 документов, ~2.65 МБ сырых, ~411 КБ текста.")] }),
      new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun("Выводы")] }),
      new Paragraph({ children: [new TextRun("Корпус подходит. Полный объём (≥30 000) планируется собрать краулером.")] }),

      new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun("2. Лабораторная работа №2. Поисковый робот")] }),
      new Paragraph({ children: [new TextRun("Реализован на Python (разрешено для выкачки). YAML-конфиг, MongoDB, нормализация URL, возобновление через очередь в БД, переобкачка по SHA-256 хешу.")] }),

      new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun("3–4. Токенизация и стемминг")] }),
      new Paragraph({ children: [new TextRun("Токенизация: в cpp_core (STL разрешён). Стемминг: lab4_cpp/stem.cpp (C++17, rule-based, генерирует stem_tests.html с группами слов). Сокращение словаря ~23% на примерах.")] }),

      new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun("5. Закон Ципфа")] }),
      new Paragraph({ children: [new TextRun("График log-log построен (lab5/zipf_plot.png). Закон Ципфа выполняется в средней части; отклонения объяснены размером корпуса. Мандельброт (a=1.05, b=1.5) лучше аппроксимирует.")] }),

      new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun("6. Булев индекс")] }),
      new Paragraph({ children: [new TextRun("Реализован в cpp_core/indexer. Бинарный формат BIDX (magic, version, reserved, прямой индекс, обратный индекс). Структуры String/IntArray/TermEntry — собственные, без STL. Термы и постинг-листы отсортированы. На примерах: ~2800 термов.")] }),

      new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun("7. Булев поиск")] }),
      new Paragraph({ children: [new TextRun("Реализован в cpp_core/searcher. Рекурсивный парсер: ! > &&/пробел > ||, поддержка скобок, устойчивость к пробелам. CLI читает запросы из stdin. Веб-интерфейс (lab7/web.py) может работать как тонкая обвязка.")] }),
      new Paragraph({ spacing: { before: 100 }, children: [new TextRun("Скорость на учебном индексе: < 1 мс на запрос. Корректность проверялась сравнением простых и сложных запросов.")] }),

      new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun("Общие выводы")] }),
      new Paragraph({ children: [new TextRun("Основные компоненты (индекс, поиск, стемминг) выполнены на C++ в соответствии с требованиями. Python используется только для разрешённых задач обвязки и выкачки. Недостатки: учебный объём корпуса, упрощённый стемминг (можно расширить до полного Snowball). Для оценки качества поиска на больших данных необходим корпус ≥30 000 документов.")] }),

      new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun("Приложения")] }),
      new Paragraph({ children: [new TextRun("Репозиторий: https://github.com/zhidenkovicktoria/IR")] }),
      new Paragraph({ children: [new TextRun("Сборка и запуск описаны в cpp_core/README.md и lab4_cpp/README.md.")] }),
      new Paragraph({ children: [new TextRun("Скрипт автотестов: run_tests.sh")] }),
    ]
  }]
});

Packer.toBuffer(doc).then(buffer => {
  fs.writeFileSync("/workspace/artifacts/Отчет_ИП_Жиденко.docx", buffer);
  console.log("Updated DOCX created");
});
