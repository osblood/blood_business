//! `JUDGE_FILE=<file> business_judge --server`: the real Rust hero_business, on a store of its own, at its
//! standard socket. It is the judge: what it answers is right by definition.

#[tokio::main]
async fn main() {
    let Ok(file) = std::env::var("JUDGE_FILE") else {
        eprintln!("JUDGE_FILE=<file> business_judge --server");
        std::process::exit(2);
    };
    herolib_core::secrets::set("HERO_BUSINESS_OSIS_MODE", "sqlite");
    herolib_core::secrets::set("HERO_BUSINESS_OSIS_PATH", &file);
    hero_business_server::run(hero_lifecycle::stamp!()).await.unwrap();
}
