use std::path::{Path, PathBuf};

use fontdue::{Font, FontSettings};

use crate::text::Weight;

/// System fonts used for characters Inter does not cover (CJK and other
/// non-Latin scripts). Loaded lazily on the first missing glyph.
pub(super) struct FallbackFonts {
    regular: Font,
    semibold: Font,
}

impl FallbackFonts {
    pub(super) fn pick(&self, weight: Weight) -> &Font {
        match weight {
            Weight::Regular => &self.regular,
            Weight::Semibold => &self.semibold,
        }
    }
}

fn load_font_file(path: &Path, collection_index: u32) -> Option<Font> {
    let bytes = std::fs::read(path).ok()?;
    Font::from_bytes(
        bytes,
        FontSettings {
            scale: 64.0,
            collection_index,
            ..FontSettings::default()
        },
    )
    .ok()
}

fn font_dirs() -> Vec<PathBuf> {
    let mut dirs = Vec::new();
    if let Ok(dir) = std::env::var("WINDIR").or_else(|_| std::env::var("SystemRoot")) {
        dirs.push(PathBuf::from(dir).join("Fonts"));
    }
    #[cfg(not(windows))]
    dirs.extend([
        PathBuf::from("/usr/share/fonts"),
        PathBuf::from("/usr/local/share/fonts"),
        PathBuf::from("/System/Library/Fonts"),
    ]);
    dirs
}

fn first_font(candidates: &[(&str, u32)], dirs: &[PathBuf]) -> Option<Font> {
    for (name, index) in candidates {
        for dir in dirs {
            if let Some(font) = load_font_file(&dir.join(name), *index) {
                return Some(font);
            }
        }
    }
    None
}

pub(super) fn load_fallback_fonts() -> Option<FallbackFonts> {
    if let Some(path) = std::env::var_os("LARP_UI_FONT_REGULAR").map(PathBuf::from) {
        let regular = load_font_file(&path, 0)?;
        let semibold = std::env::var_os("LARP_UI_FONT_SEMIBOLD")
            .map(PathBuf::from)
            .and_then(|p| load_font_file(&p, 0))
            .unwrap_or_else(|| regular.clone());
        return Some(FallbackFonts { regular, semibold });
    }
    let dirs = font_dirs();
    let regular = first_font(
        &[
            ("msyh.ttc", 0),
            ("msyh.ttf", 0),
            ("Deng.ttf", 0),
            ("simhei.ttf", 0),
            ("simsun.ttc", 0),
            ("NotoSansCJK-Regular.ttc", 0),
            ("NotoSansSC-Regular.otf", 0),
            ("NotoSansSC-Regular.ttf", 0),
        ],
        &dirs,
    )?;
    let semibold = first_font(
        &[
            ("msyhbd.ttc", 0),
            ("msyhbd.ttf", 0),
            ("Dengb.ttf", 0),
            ("simhei.ttf", 0),
        ],
        &dirs,
    )
    .unwrap_or_else(|| regular.clone());
    Some(FallbackFonts { regular, semibold })
}
